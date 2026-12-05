# S1-S2-GEDI fetches

A small app for building mangrove biomass training data. You pick a site (or draw one on a map) and the app:

1. exports Sentinel-2 (12 bands), Sentinel-1 (VV, VH) and GEDI L4A AGBD on a 10 m grid from Earth Engine to
   **your** Google Drive, one GeoTIFF per year;
2. downloads the files to your PC;
3. builds the matching GEDI `shot_number` raster for each year and checks it against the GEDI band;
4. uploads both to the Hugging Face dataset
   [`WindyTheNguyen/camau-s1-s2-gedi`](https://huggingface.co/datasets/WindyTheNguyen/camau-s1-s2-gedi);
5. deletes the files from your Drive (and optionally from your PC).

Files are about 1 GB per 1,000 km² per year, so downloads and uploads take a while.

## One-time setup

You need your own Google Cloud project and your own Drive. Nothing is shared between team members except the
Hugging Face dataset.

1. **Python 3.12 or newer**, then in this folder:
   ```
   pip install -r requirements.txt
   ```
2. **Google Cloud project:**
   - create a project (or use an existing one) at [console.cloud.google.com](https://console.cloud.google.com)
     and register it for Earth Engine at
     [code.earthengine.google.com/register](https://code.earthengine.google.com/register) (noncommercial use is
     free);
   - in that project, enable the **Google Drive API** (APIs & Services → Library → Google Drive API → Enable).
     The app reads and deletes the exported files through it.
3. **Hugging Face:** create an account and a token with **write** access at
   [huggingface.co/settings/tokens](https://huggingface.co/settings/tokens).
4. Start the app (see below) and fill in the sidebar:
   - **Earth Engine project:** your project id, then **Sign in and save**. A browser tab opens for Google
     sign-in. **Tick every permission box**: Drive access is needed, not only Earth Engine.
   - **Hugging Face:** paste the token and **Save token**.

   Both are saved to `.env` in this folder (see `.env.example`). `.env` is gitignored; never commit it or share
   your token.

The preset site **CaMau** uses an Earth Engine asset in the maintainer's project. If it fails with a permission
error, ask the maintainer to share the asset with your Google account.

## Running

```
python -m streamlit run app.py
```

(`streamlit run app.py` also works if Python's Scripts folder is on your PATH.) The app opens in your browser.
Stop it with **Ctrl+C** in the terminal. **After pulling code changes, stop and start it again**; reloading the
browser page is not enough.  Or double click one of the two files, `Start (Windows).bat ` or `Start (Mac).command` to automatically download the requirements, and start the app.

### 1. Choose a site

- **Pick a site:** choose a preset or a site you saved earlier, then **Use this site**.
- **Draw a new site:** draw a rectangle with the square tool, type a country and a name (both go into the file
  names), then **Save this site**. The caption shows its area and whether it will be cut into pieces.

Sites larger than the tile size (10,000 km² by default) are cut into pieces, and only pieces with enough
mangrove are exported. Each piece is uploaded under `<SITE>/<SITE><n>/` on Hugging Face.

### 2. Run the job

1. Choose the **Years** (each year runs from 25 July to 25 July of the next year). For a first test, pick one.
2. **Start exports.** Earth Engine starts one export per year (and per piece). They run on Google's servers,
   so you can close the app and come back later. You can also watch them in the Tasks tab of the
   [Earth Engine Code Editor](https://code.earthengine.google.com).
3. **Refresh status** shows progress. A row changes to `exported` when its export has finished.
4. **Download & upload** downloads the finished exports, builds the `shot_number` files, uploads to Hugging
   Face and cleans up Drive. Keep the app open while it runs.

The **stage** column shows where each year is:

| Stage | Meaning |
| --- | --- |
| `started` / `running` | export running on Earth Engine |
| `exported` | export finished, waiting for **Download & upload** |
| `downloaded` | files on your PC |
| `shots_done` | `shot_number` file built and matched |
| `pushed` | uploaded to Hugging Face |
| `cleaned` | done; Drive copy deleted |
| `no_gedi` | no usable GEDI shots that year; nothing to export |
| `failed, ...` | the error message follows; see below |

Progress is saved in `work/jobs/` after every step. If the app or your PC stops, start it again, pick the same
site and press the same button. Finished steps are skipped.

### If a row says `failed`

Fix the cause (sign-in, token, disk space, network), then press **Start exports** again for that site. Files
already on your PC are detected and the job continues from there; nothing is exported twice.

## Uploads go through pull requests

If you are not the dataset owner, each upload opens a **pull request** on the Hugging Face dataset instead of
committing directly. The owner reviews and merges it. Don't upload the same site and year again before your PR
is merged, or you'll open a duplicate PR.

## Where files go

```
work/
  sites/<country>/<name>.json        sites you drew
  jobs/<country>_<name>.json         job progress
  tiling/<country>/<name>.json       how a big site was cut into pieces
  data/<country>/<site>/S1_S2_GEDI/  downloaded rasters (deleted after upload if the box is ticked)
  data/<country>/<site>/shot_number/ shot_number rasters, shot tables, check report
```

On Hugging Face: `<site>/S1_S2_GEDI/` and `<site>/shot_number/`.

## Settings

Defaults (years, date window, cloud limit, tile size, size limits, dataset repo) are in
`s1_s2_gedi/config.py`. Preset sites are in `s1_s2_gedi/presets.py`.

## Downloading the dataset on a server

`scripts/get_regions.py` downloads chosen sites from Hugging Face, for example onto an HPC server. Instructions
are at the top of the file.
