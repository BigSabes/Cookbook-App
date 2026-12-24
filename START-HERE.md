# Nonna's Notebook — Tuscan Bistro redesign, first pass

## What's included

- Approved emblem, name and "The Community Cookbook" tagline.
- Deep olive navigation, brass accents and warm cream desktop workspace; darker mobile interface with cream recipe-reading sheets.
- Actual cookbook names shown as clickable covers on the home screen.
- Reworked sign-in, recipe cards, recipe details, account and import screens; existing behavior retained.
- Updated PWA manifest and cache, with resized versions of your emblem as temporary icons.

**Baseline:** the latest saved index.html with the authentication update (88,765 bytes; SHA-256 acc27e9af26b8bfce301cd21bb549192380d25c10a67371392d7a357ab133e74) and saved sw.js v6-auth. The live GitHub repository was not accessible. Compare the branch's files to this baseline first; if you've made later edits, don't overwrite them without merging those changes.

The selected font families are declared in CSS with Georgia/system-font fallbacks, not bundled yet. The original logo art is unchanged; the WebP and PNGs are sized for web delivery. The banner uses the emblem and olive palette rather than a new landscape photograph. Community feeds, contributor profiles, comments, light-theme toggle, simplified app icon and recipe image optimization are deferred.

## 0. Quick visual preview (optional)

Open local-preview.html from the extracted ZIP in your browser. It is a visual demo using fictional sample data, no service worker or live Supabase connection. Writes/imports aren't meant to work. Never deploy this demo file. For real tests, follow the instructions below.

## 1. Create the isolated branch in GitHub

1. Open your current repository. Confirm the production Pages publishing branch/folder under Settings → Pages (likely main and /(root)). Leave the setting unchanged.
2. Return to Code and use the branch selector while on your current production branch. Enter redesign/tuscan-bistro and create it from the production branch.
3. Check the branch selector says redesign/tuscan-bistro.
4. Extract this ZIP. Open the upload/ folder and upload its seven files, not the folder itself, to the same directory that already contains index.html:
   - index.html
   - tuscan.css
   - brand-emblem.webp
   - icon-192.png
   - icon-512.png
   - manifest.webmanifest
   - sw.js
5. Commit the seven files to the redesign branch. Leave remaining repository files intact. If production uses /docs rather than the repository root, place the seven files in /docs instead.
6. Do not merge into main or change GitHub Pages' source yet.

If a newer index/sw/manifest exists on GitHub than the saved baseline, request a merge against those files before uploading. The provided manifest is a new equivalent with relative scope/start URL, existing icon filenames and a GET share target; the original manifest was not available for comparison. If the existing one has other settings, carry them over.

## 2. Set up a new Cloudflare Pages staging project

Create a separate Pages project; do not edit the existing recipe-import Worker.

1. In Cloudflare, go to Workers & Pages, create an application, choose Pages and Connect to Git. If offered several app types, find the Pages/Git integration option rather than creating another API Worker. Authorize the repository if needed.
2. Use the current app repository and a new project name such as nonnas-notebook-preview (availability not checked).
3. Configure the new project's production branch (production only for this staging project) as redesign/tuscan-bistro. That gives it a stable URL even though it is a test-only site. Disable builds for other branches if desired.
4. Framework preset: None. Root directory: repository root; if the frontend is in docs, set root directory to docs.
5. To deploy only the frontend files, use this build command:

       mkdir -p dist && cp index.html tuscan.css sw.js manifest.webmanifest brand-emblem.webp icon-192.png icon-512.png dist/

   Build output directory: dist. If the repository contains only public frontend files, a blank build command and output directory . is also possible. The allowlisted copy above avoids deploying unrelated repository files.
6. Save and deploy. Copy the actual stable https://<project>.pages.dev/ address Cloudflare gives you. New commits to the redesign branch will redeploy it automatically.
7. Do not attach the production domain or change GitHub Pages settings. The original application stays live.

Official guides:
- https://developers.cloudflare.com/pages/configuration/git-integration/
- https://developers.cloudflare.com/pages/configuration/branch-build-controls/
- https://developers.cloudflare.com/pages/configuration/build-configuration/
- https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site

## 3. Keep the existing integrations

### Supabase

The included frontend deliberately retains the current project's URL and publishable key (not a service-role key), so the staging interface uses the same live database. A branch is not a separate database. Use a disposable test account and isolated cookbook and avoid editing production recipes. For destructive or schema testing, make a separate Supabase project and move required schema/RLS to it, then change staging config only.

In Supabase → Authentication → URL Configuration:
- Leave Site URL pointing at the current production app.
- Keep existing approved redirect URLs.
- Add these exact URLs, substituting the actual Cloudflare project domain:

      https://<project>.pages.dev/
      https://<project>.pages.dev/?auth=confirm
      https://<project>.pages.dev/?auth=recovery

- Test confirmation and reset with a test account; if custom email templates hard-code production URLs or use Site URL rather than the generated confirmation URL, review them separately. Do not relax the allowlist with a public wildcard.
- No database tables, RLS, storage buckets or authentication logic are intentionally changed in this visual release.

Docs: https://supabase.com/docs/guides/auth/redirect-urls

### Existing recipe import Worker

No change is required to the endpoint URL. If it accepts all origins already, it may work directly. If its CORS policy restricts origins, add the exact new stable Pages origin to the allowlist while retaining production; return appropriate CORS headers to OPTIONS and POST. Don't make a broad wildcard change just to test. Test the importer from both sites afterwards. The existing deployed Worker code and its CORS response have not been verified here.

## 4. Test before merging

Use separate browser profiles or a private window for production and staging. On iPhone, open the new URL in Safari first; optionally install the test PWA separately after it passes.

| Area | Test | Expected result |
|---|---|---|
| Isolation | Open live GitHub Pages URL before and after deploying staging | Original design still appears |
| Desktop | 1440px and 1024px widths | Sidebar, cards, search, forms and scrolling work |
| Phone | iPhone portrait + landscape, Safari | Bottom tabs stay reachable, no clipped controls/sideways scroll |
| Authentication | Register disposable account, confirm email, sign in/out | Redirect returns to staging; account remains usable |
| Password recovery | Request reset, use fresh link, then expired/used link | Correct recovery screen; invalid links handled |
| Cookbooks | Create test collections, switch via cover/book selector | Correct collection opens |
| Sharing | Create shared test cookbook and invite another test account | Invite joins correct cookbook, expected role restrictions |
| Importing | Import a recipe URL | Worker fills recipe for review |
| Recipe detail | Edit test recipe, favorite, check ingredients, use cooking mode | Same functionality as production |
| Notes | Add private note in test account | Another test account cannot see it |
| PWA | Reload, update service worker, add to home screen | New assets and cache update; live app still separate |
| Data isolation | Check test-account cookbooks from both URLs | Same live project synchronizes only permitted data |

## 5. Release

When the checklist passes, create a pull request from redesign/tuscan-bistro into main; review and merge only when ready. Production GitHub Pages will rebuild from its existing source. Retain a rollback commit or revert the merge if needed.

When changing CSS, icons, HTML or cached shell files again, bump the service worker cache version in sw.js so installed PWAs refresh assets. The new cache identifier includes app scope and does not delete old caches belonging to other apps on the same host.

## Verification completed locally

- Node JS syntax checks passed for both inline scripts and the service worker.
- Checked duplicate IDs, retained application IDs, all static asset references and manifest icon paths.
- Confirmed the existing API endpoint, Supabase public configuration, redirect builder, reset call and importer handler are unchanged.
- Ran a mocked service-worker check covering shell precache, fresh navigation, offline shell, offline auth guard and external request bypass.
- Local Playwright smoke test could not execute because the browser binary was missing. The provided browser test is not a passed test. Actual deployment, Safari/iPhone, Supabase auth and Worker CORS still need the checklist. No backend calls or changes were made.


Optional developer tests after extracting the ZIP:
- Run node test/check-sw.cjs from the extracted folder.
- Install Python Playwright and its Chromium browser, then in one terminal run python -m http.server 8765 --directory upload and in another run python test/smoke.py. It mocks third-party requests and writes screenshot files to test/. These are optional, not GitHub deployment steps.
