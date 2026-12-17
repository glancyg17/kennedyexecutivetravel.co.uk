# Homepage showroom (3D)

`main.js` is the scroll-driven showroom behind the top of the homepage: a dark hall where each car hangs as a lit print at the photo's own shape, and the camera glides from one to the next as you scroll. Same approach as the preséntame. home.

- Which photos and words appear: `SHOWROOM` in `tools/site/content.py`. The page passes the photos to the scene as `window.__PRINTS`.
- Build the script after changing `main.js` (see the top of `build.mjs`). Pages are still built with `python3 tools/site/build.py`.
- Without WebGL, or with JavaScript off, the same sections show the photos as normal images and the opening photo reel, so the page is always complete.
