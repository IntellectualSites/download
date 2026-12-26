# IntellectualSites download archive

Static site with older builds of FastAsyncWorldEdit, FastAsyncVoxelSniper and PlotSquared, served from the `gh-pages` branch at <https://intellectualsites.github.io/download/>. Supported builds are not hosted here, get them from Modrinth, or Spigot for PlotSquared.

Only archive builds that are not on Modrinth or Spigot, and only the last one per Minecraft version range. For unsupported versions that are on either platform, link to them instead. Put the jar in `artifacts/<Project>/` and add a row with its size and MD5 (`md5 <file>` or `md5sum <file>`) to the project page. `script/verify.js` adds a copyable command to each row that downloads the jar and checks its MD5, `style/default.css` styles every page.

Every page has a `noindex` tag, so search engines show the docs and Modrinth instead of this archive. Keep it on new pages.

There is no build step. Run `python3 preview.py` to preview the site at <http://localhost:8000>, including the 404 page.

Pull requests to `gh-pages` are checked by `.github/workflows/check-site.yml`: page structure, links, MD5s, file sizes and a GitHub Pages build. Run `python3 .github/scripts/check_site.py` to do the same checks locally, without the build.
