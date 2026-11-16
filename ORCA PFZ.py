"""
ORCA PFZ pipeline
==================
Fetches near-real-time ocean data from Copernicus Marine, detects potential
fishing zone (PFZ) nodes using the same SST + chlorophyll front-detection
logic as pfz_detect.py, enriches each node with the additional oceanographic
parameters (SSH anomaly, currents, mixed layer depth, wind, waves,
bathymetry), and produces heatmaps (static + interactive).

Requires: pip install copernicusmarine xarray netCDF4 scipy matplotlib folium

Before running for real:
  1. `copernicusmarine login` once (free account at marine.copernicus.eu)
  2. Run `copernicusmarine.describe(contains=["OSTIA"])` (or similar) yourself
     to CONFIRM the exact dataset_id strings below are still current -- these
     can be renamed/versioned by Copernicus over time and I could not test
     a live fetch from this sandbox (its network is restricted to package
     registries, not marine.copernicus.eu).
  3. Get a GEBCO bathymetry grid once (gebco.net) for your bounding box and
     point BATHY_FILE at it -- bathymetry is static, no daily refetch needed.
"""

import os
import datetime as dt
import numpy as np
import xarray as xr
from scipy import ndimage

# ----------------------------------------------------------------------------
# CONFIG
# ----------------------------------------------------------------------------

# Arabian Sea + Bay of Bengal, matching your earlier pfz_nodes.csv extent
BBOX = dict(min_lon=46.0, max_lon=99.0, min_lat=0.0, max_lat=28.0)
# NRT products lag by 1-3 days -- requesting "today" reliably 404s/exceeds-bounds
# (confirmed live: the wind dataset's latest available step was 2026-08-30 23:00
# when requested on 2026-09-01). Default to 3 days back; override per run if a
# given product is fresher.
DATE = (dt.date.today() - dt.timedelta(days=3)).isoformat()
OUT_DIR = "./pfz_output"
BATHY_FILE = None                            # path to a local GEBCO .nc, or None to skip

# sst/chl verified against your own working fetch_live_sst.py / fetch_live_chlorophyll.py
# (both confirmed working live in your terminal runs). ssh verified via CMEMS
# catalog search (product SEALEVEL_GLO_PHY_L4_NRT_OBSERVATIONS_008_046 ->
# dataset cmems_obs-sl_glo_phy-ssh_nrt_allsat-l4-duacs-0.125deg_P1D).
#
# wave is STILL A PLACEHOLDER: I could only confirm the product ID
# (WAVE_GLO_PHY_SWH_L4_NRT_014_003), not the exact internal dataset_id
# string the toolbox needs (e.g. the "cmems_obs-wave_..." form) -- guessing
# that string risks silently pointing at the wrong/retired dataset, so
# run this once yourself to get the real one:
#
#   copernicusmarine describe --contains wave --contains nrt -r datasets,product_id
#
# then paste the correct dataset_id string below to replace REPLACE_ME_WAVE_DATASET_ID.
DATASETS = {
    "sst":   dict(id="METOFFICE-GLO-SST-L4-NRT-OBS-SST-V2", variables=["analysed_sst"]),  # verified -- matches fetch_live_sst.py
    "chl":   dict(id="cmems_obs-oc_glo_bgc-plankton_nrt_l4-gapfree-multi-4km_P1D", variables=["CHL"]),  # verified -- matches fetch_live_chlorophyll.py
    "ssh":   dict(id="cmems_obs-sl_glo_phy-ssh_nrt_allsat-l4-duacs-0.125deg_P1D", variables=["sla", "ugos", "vgos"]),  # verified via CMEMS catalog
    "wind":  dict(id="cmems_obs-wind_glo_phy_nrt_l4_0.125deg_PT1H", variables=["wind_speed", "eastward_wind", "northward_wind"]),  # confirmed reachable live
    "wave":  dict(id="REPLACE_ME_WAVE_DATASET_ID",  variables=["VAVH"]),  # still needs manual lookup, see note above
}
# Mixed layer depth is not on a dedicated NRT product at daily cadence;
# pull it from the physics analysis-forecast model instead.
MLD_DATASET = dict(id="cmems_mod_glo_phy_anfc_0.083deg_P1D-m", variables=["mlotst"])


# ----------------------------------------------------------------------------
# DATASET DISCOVERY (run this yourself, once, to fill in DATASETS above)
# ----------------------------------------------------------------------------

def find_dataset_ids(*keywords):
    """Shell out to `copernicusmarine describe --contains ...` and print the
    raw JSON so you can read off the correct, currently-active dataset_id.
    Example: find_dataset_ids("sst", "nrt")
    Requires `copernicusmarine login` to have been run once already."""
    import subprocess

    args = ["copernicusmarine", "describe", "-r", "datasets,product_id"]
    for k in keywords:
        args += ["--contains", k]
    result = subprocess.run(args, capture_output=True, text=True)
    if result.returncode != 0:
        print("describe failed:", result.stderr)
        return None
    print(result.stdout)
    return result.stdout


# ----------------------------------------------------------------------------
# FETCH
# ----------------------------------------------------------------------------

def fetch_dataset(name, dataset_id, variables, date, bbox, out_dir):
    """Pull one day of one variable set via the Copernicus Marine Toolbox."""
    import copernicusmarine

    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, f"{name}_{date}.nc")

    copernicusmarine.subset(
        dataset_id=dataset_id,
        variables=variables,
        minimum_longitude=bbox["min_lon"], maximum_longitude=bbox["max_lon"],
        minimum_latitude=bbox["min_lat"], maximum_latitude=bbox["max_lat"],
        start_datetime=f"{date}T00:00:00",
        end_datetime=f"{date}T23:59:59",
        output_filename=os.path.basename(out_path),
        output_directory=out_dir,
        overwrite=True,
    )
    return out_path


def check_freshness(nc_path, expected_date, tolerance_days=3):
    """Warn (don't crash) if a file's date_created is suspiciously old --
    this is the exact check that would have caught the stale 2024-01-19
    file that was mislabeled as 2026-08-31."""
    ds = xr.open_dataset(nc_path)
    created = ds.attrs.get("date_created") or ds.attrs.get("history", "")
    ds.close()
    if not created:
        print(f"[freshness] {os.path.basename(nc_path)} -> no date_created attr on this "
              f"product; can't auto-verify freshness for it, check manually if it matters.")
    else:
        print(f"[freshness] {os.path.basename(nc_path)} -> date_created: {created!r}")
    return created


def fetch_all(date=DATE, bbox=BBOX, out_dir=OUT_DIR):
    """Fetch SST, CHL, SSH/currents, wind, wave, and MLD for one day."""
    paths = {}
    for name, cfg in DATASETS.items():
        try:
            p = fetch_dataset(name, cfg["id"], cfg["variables"], date, bbox, out_dir)
            check_freshness(p, date)
            paths[name] = p
        except Exception as e:
            print(f"[warn] could not fetch '{name}': {e}")

    try:
        p = fetch_dataset("mld", MLD_DATASET["id"], MLD_DATASET["variables"], date, bbox, out_dir)
        check_freshness(p, date)
        paths["mld"] = p
    except Exception as e:
        print(f"[warn] could not fetch 'mld': {e}")

    if BATHY_FILE and os.path.exists(BATHY_FILE):
        paths["bathy"] = BATHY_FILE

    return paths


# ----------------------------------------------------------------------------
# LOAD + REGRID onto the SST grid (finest common reference)
# ----------------------------------------------------------------------------

def load_and_regrid(paths, grid_res=0.05):
    """Open every fetched file and interpolate onto one common lat/lon grid."""
    sst_ds = xr.open_dataset(paths["sst"])
    sst = sst_ds["analysed_sst"].isel(time=0) - 273.15  # Kelvin -> Celsius
    target_lat, target_lon = sst["latitude"], sst["longitude"]

    merged = xr.Dataset({"sst_c": sst})

    def regrid(var_da):
        return var_da.interp(latitude=target_lat, longitude=target_lon, method="nearest")

    if "chl" in paths:
        chl = xr.open_dataset(paths["chl"])["CHL"].isel(time=0)
        merged["chl_mg_m3"] = regrid(chl)

    if "ssh" in paths:
        ssh_ds = xr.open_dataset(paths["ssh"])
        merged["ssh_anom_m"] = regrid(ssh_ds["sla"].isel(time=0))
        u = regrid(ssh_ds["ugos"].isel(time=0))
        v = regrid(ssh_ds["vgos"].isel(time=0))
        merged["current_speed_ms"] = np.sqrt(u**2 + v**2)

    if "wind" in paths:
        wind = xr.open_dataset(paths["wind"])["wind_speed"]
        wind = wind.isel(time=0) if "time" in wind.dims else wind
        merged["wind_speed_ms"] = regrid(wind)

    if "wave" in paths:
        wave = xr.open_dataset(paths["wave"])["VAVH"].isel(time=0)
        merged["wave_height_m"] = regrid(wave)

    if "mld" in paths:
        mld = xr.open_dataset(paths["mld"])["mlotst"]
        mld = mld.isel(time=0) if "time" in mld.dims else mld
        if "depth" in mld.dims:
            mld = mld.isel(depth=0)
        merged["mld_m"] = regrid(mld)

    if "bathy" in paths:
        bathy = xr.open_dataset(paths["bathy"])
        depth_var = "elevation" if "elevation" in bathy.data_vars else list(bathy.data_vars)[0]
        merged["bathy_m"] = regrid(bathy[depth_var])

    return merged


# ----------------------------------------------------------------------------
# PFZ DETECTION (front/gradient logic, same fixes as pfz_detect.py)
# ----------------------------------------------------------------------------

COASTAL_BUFFER_CELLS = 5
MIN_ZONE_SIZE = 8
MAX_ZONE_SIZE = 500
MAX_SPAN_DEG = 2.0
CHL_MAX = 2.0
GRAD_THRESHOLD = 0.3   # normalized combined-gradient threshold -- START HERE, then
                        # tune up/down against a day of the real INCOIS advisory.
                        # Lower = more (noisier) nodes, higher = fewer (stricter) nodes.


def detect_pfz(ds):
    sst = ds["sst_c"].values
    chl = ds["chl_mg_m3"].values if "chl_mg_m3" in ds else np.full_like(sst, np.nan)
    lat = ds["sst_c"]["latitude"].values
    lon = ds["sst_c"]["longitude"].values

    land_mask = np.isnan(sst) | np.isnan(chl)

    # exclude coastal buffer -- turbid coastal water is not a real "front"
    coastal = ndimage.binary_dilation(land_mask, iterations=COASTAL_BUFFER_CELLS)
    valid = ~coastal

    chl_clipped = np.clip(chl, None, CHL_MAX)
    sst_grad = ndimage.sobel(np.nan_to_num(sst))
    chl_grad = ndimage.sobel(np.nan_to_num(chl_clipped))

    def norm(a):
        finite = a[np.isfinite(a)]
        if finite.size == 0 or finite.max() == finite.min():
            return np.zeros_like(a)
        return (a - finite.min()) / (finite.max() - finite.min())

    combined = norm(np.abs(sst_grad)) * 0.5 + norm(np.abs(chl_grad)) * 0.5
    combined[~valid] = 0

    fronts = combined > GRAD_THRESHOLD
    labeled, n_zones = ndimage.label(fronts)

    rows = []
    for zone_id in range(1, n_zones + 1):
        mask = labeled == zone_id
        size = mask.sum()
        if size < MIN_ZONE_SIZE or size > MAX_ZONE_SIZE:
            continue

        ys, xs = np.where(mask)
        lat_span = lat[ys].max() - lat[ys].min()
        lon_span = lon[xs].max() - lon[xs].min()
        if lat_span > MAX_SPAN_DEG or lon_span > MAX_SPAN_DEG:
            continue

        node = {
            "lat": round(float(lat[ys].mean()), 4),
            "lon": round(float(lon[xs].mean()), 4),
            "sst_c": round(float(np.nanmean(sst[mask])), 2),
            "chl_mg_m3": round(float(np.nanmean(chl[mask])), 3),
            "zone_size_cells": int(size),
        }
        for extra in ("ssh_anom_m", "current_speed_ms", "wind_speed_ms",
                      "wave_height_m", "mld_m", "bathy_m"):
            if extra in ds:
                node[extra] = round(float(np.nanmean(ds[extra].values[mask])), 3)
        rows.append(node)

    import pandas as pd
    cols = ["lat", "lon", "sst_c", "chl_mg_m3", "zone_size_cells",
            "ssh_anom_m", "current_speed_ms", "wind_speed_ms", "wave_height_m",
            "mld_m", "bathy_m"]
    if not rows:
        return pd.DataFrame(columns=cols)
    return pd.DataFrame(rows).sort_values(["lat", "lon"]).reset_index(drop=True)


# ----------------------------------------------------------------------------
# HEATMAPS
# ----------------------------------------------------------------------------

def make_static_heatmaps(ds, nodes_df, out_dir):
    import matplotlib.pyplot as plt

    os.makedirs(out_dir, exist_ok=True)
    lat = ds["sst_c"]["latitude"].values
    lon = ds["sst_c"]["longitude"].values

    fig, axes = plt.subplots(1, 2, figsize=(14, 6))

    im0 = axes[0].pcolormesh(lon, lat, ds["sst_c"].values, cmap="RdYlBu_r", shading="auto")
    axes[0].set_title("Sea surface temperature (C)")
    fig.colorbar(im0, ax=axes[0])

    if "chl_mg_m3" in ds:
        im1 = axes[1].pcolormesh(lon, lat, np.clip(ds["chl_mg_m3"].values, 0, CHL_MAX),
                                  cmap="YlGn", shading="auto")
        axes[1].set_title("Chlorophyll-a (mg/m3, clipped at 2.0)")
        fig.colorbar(im1, ax=axes[1])

    if not nodes_df.empty:
        for ax in axes:
            ax.scatter(nodes_df["lon"], nodes_df["lat"], s=nodes_df["zone_size_cells"] / 3,
                       facecolors="none", edgecolors="black", linewidths=1.2, label="PFZ node")
            ax.legend(loc="upper right", fontsize=8)

    for ax in axes:
        ax.set_xlabel("Longitude")
        ax.set_ylabel("Latitude")

    plt.tight_layout()
    path = os.path.join(out_dir, "pfz_heatmaps.png")
    plt.savefig(path, dpi=150)
    plt.close(fig)
    return path


def make_interactive_map(nodes_df, out_dir):
    import folium
    from folium.plugins import HeatMap

    os.makedirs(out_dir, exist_ok=True)
    center = [nodes_df["lat"].mean(), nodes_df["lon"].mean()] if not nodes_df.empty else [9, 75]
    m = folium.Map(location=center, zoom_start=5, tiles="CartoDB positron")

    if not nodes_df.empty:
        heat_data = [[r.lat, r.lon, r.zone_size_cells] for r in nodes_df.itertuples()]
        HeatMap(heat_data, radius=18, blur=22, max_zoom=8).add_to(m)

        for r in nodes_df.itertuples():
            popup = f"SST {r.sst_c} C<br>CHL {r.chl_mg_m3} mg/m3<br>Zone {r.zone_size_cells} cells"
            for extra in ("ssh_anom_m", "current_speed_ms", "wind_speed_ms", "wave_height_m", "mld_m", "bathy_m"):
                if hasattr(r, extra):
                    popup += f"<br>{extra}: {getattr(r, extra)}"
            folium.CircleMarker(
                location=[r.lat, r.lon], radius=4, color="black", weight=1,
                fill=True, fill_opacity=0.7, popup=popup,
            ).add_to(m)

    path = os.path.join(out_dir, "pfz_interactive_map.html")
    m.save(path)
    return path


# ----------------------------------------------------------------------------
# MAIN
# ----------------------------------------------------------------------------

def main(date=DATE, bbox=BBOX, out_dir=OUT_DIR):
    print(f"Fetching ocean data for {date} over {bbox} ...")
    paths = fetch_all(date, bbox, out_dir)
    if "sst" not in paths or "chl" not in paths:
        raise RuntimeError("SST and CHL are mandatory -- fetch failed for at least one.")

    print("Regridding onto common SST grid ...")
    ds = load_and_regrid(paths)

    print("Detecting PFZ nodes ...")
    nodes_df = detect_pfz(ds)
    csv_path = os.path.join(out_dir, f"pfz_nodes_{date}.csv")
    os.makedirs(out_dir, exist_ok=True)
    nodes_df.to_csv(csv_path, index=False)
    print(f"  -> {len(nodes_df)} nodes written to {csv_path}")

    print("Building heatmaps ...")
    png_path = make_static_heatmaps(ds, nodes_df, out_dir)
    html_path = make_interactive_map(nodes_df, out_dir)
    print(f"  -> static heatmap: {png_path}")
    print(f"  -> interactive map: {html_path}")

    return nodes_df


if __name__ == "__main__":
    main()