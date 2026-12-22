THE RECIPE EDIT — FIRST VERSION

WHAT'S INCLUDED
- Mobile-first cookbook interface with an editorial, warm-paper visual style.
- Add and edit recipes, categories, tags, prep/cook times, servings, photos, ingredients, instructions, notes, and source links.
- Search recipes by title, category, tags, and ingredients.
- Favorites, category browsing, ingredient check-off, and step-by-step cooking mode.
- Local IndexedDB storage in the iPhone browser; recipes remain on that device/browser.
- JSON backup export and import.
- Installable PWA shell with offline app-shell caching.
- Web Share Target support for sharing a URL/text into the installed app on compatible browsers.

IMPORTANT LIMITATIONS IN THIS MVP
- The app does not yet call an AI service. The “Organize pasted text” helper is a basic text organizer; verify every measurement and instruction before saving.
- Importing a URL directly from a social platform does not guarantee access to the post's caption/transcript/media. Paste the caption or transcript into the import form when needed.
- Automatic website extraction is not included yet. Many websites block browser-side retrieval (CORS); a secure server-side extraction/AI service is the next development step.
- Uploaded recipe photos are stored in the browser's local database. Large photos may use substantial iPhone storage.
- Data is local to this browser installation. Clearing Safari website data can erase it. Export backups regularly. There is no cross-device sync yet.

INSTALL ON IPHONE (ONE-TIME SETUP)
1. Host this folder over HTTPS using a static host such as GitHub Pages, Netlify, or Cloudflare Pages. Upload all files without changing their names or folder structure.
2. Open the resulting HTTPS website in Safari on your iPhone.
3. Tap Share, then “Add to Home Screen”. Enable “Open as Web App” if that option appears, then tap Add.
4. Launch The Recipe Edit from the new Home Screen icon.
5. To back up recipes, tap the top-left export icon in the app and save the JSON file somewhere safe.

SHARE RECIPES INTO THE APP
After installation, use the iOS Share sheet on a supported website or social post and choose The Recipe Edit if it appears. The share target accepts shared title/text/URL when the browser and source provide them. If it does not appear, copy the link and paste it into the app's source URL field; paste caption/transcript text in the text area.

PRIVACY
Recipes are saved in IndexedDB in the browser on this iPhone. This static app does not send saved recipes to a server. Hosting serves the app files; it does not provide recipe sync. Future AI extraction would send only the material you choose to submit to the configured AI service, and should be disclosed clearly before enabling it.
