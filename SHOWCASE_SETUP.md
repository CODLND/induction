# Then & Now showcase

`showcase.html` is a set of one-screen pages that show the organisation's past and present. Admins edit the
pages, and a display screen shows whichever page you pick.

| View | URL | Who uses it |
|---|---|---|
| Display | `showcase.html` (or `showcase.html?page=<id>` for a specific page) | The screen or projector. Pick a page from the dropdown at the top |
| Editor | `showcase.html?view=edit`, or the ✎ button on the display | Admins: create, edit, reorder and delete pages |

For a step-by-step guide with screenshots, see [`showcase-guide.html`](showcase-guide.html) (also linked from the editor and the Induction Hub tile).

## One-time setup

It uses the same Firebase project as `healthcare.html`. One step is needed:

1. Open the [Firebase console](https://console.firebase.google.com) → **Firestore Database → Rules**.
2. Paste in the whole of [`firestore.rules`](firestore.rules) (it now includes `sc_pages` and `sc_images`) and
   click **Publish**.

Pushing to `main` deploys the page automatically (see `.github/workflows/deploy.yml`). It is then at
`https://induction-5725a.web.app/showcase.html`.

To try it without Firebase, add `?demo=1` to the URL. Everything is then stored in that browser only.

## Layouts

| Layout | Use it for |
|---|---|
| **Before / After** | Two photos with a draggable line. Text can sit on the left, the right, over the photo, or be hidden. The line can go left↔right or top↕bottom. |
| **Full-screen** | One background photo with a headline and up to 4 key numbers. |
| **Split story** | A photo on one half and a longer story on the other. |
| **Gallery** | A grid of photos with captions. On the display, click a photo to see it full screen. |
| **Snapshots** | A timeline of moments (year, title, photo, short text). Five fit on screen; more scroll sideways. |

Every page also has a dark or light theme, an accent colour, and a choice of a modern or classic serif title font.

## Editor tips

- **Photos:** click an image box or drag a photo onto it. Photos are shrunk and compressed in the browser before
  saving (about 0.5 MB each), so large camera photos are fine.
- **Several photos at once:** in Gallery and Snapshots, use **Add photos**. A year in the file name
  (for example `office-1987.jpg`) fills in the year on a Snapshot.
- **Changes save automatically** and appear on any open display within a second or two.
- **Duplicate** a page (the copy icon in the page list) to make a new version without starting over.
- **Add sample pages** creates one example of each layout with illustrated placeholder pictures. The Snapshots
  sample is a CPF history timeline (1955 to 2025). Samples that already exist are skipped, so delete one first to re-create it.

## Export to a standalone file

**⤓ Export** in the editor's top bar saves the pages you tick as one `.html` file. The file holds those pages, their
photos and the fonts. It has **no JavaScript**, so it works offline and on computers that block scripts. It is a copy
at that moment, so export again after making changes.

How it works: the editor fetches `showcase.html` for its `<head>` (styles), inlines the Latin Google Fonts as data
URLs, and renders each page with the same slide templates into a `<section id="page-N">`, with photos as data URLs.
CSS from `exportCss()` does the rest:

- `:target` shows one page. The first page shows when there's no `#page-N` in the address.
- On Before / After, 50 hover zones set a registered `--pos` property, so the line follows the mouse.
- On Snapshots, the timeline scrolls sideways. `::scroll-button()` gives round arrows where the browser supports it
  (Chrome and Edge), and a scroll-driven animation fades the edges.
- On Gallery, a radio button in each photo opens it full size.
- A `min(tan(atan2(100vw, 1920px)), …)` scale fits the 1920×1080 stage to the window.

## Display tips

- `←` / `→` (or a clicker) moves between pages. `F` toggles full screen.
- **Auto** cycles through all pages every 10–60 seconds, with a progress bar at the bottom.
- The controls and cursor hide after 3 seconds without movement.
- Each screen remembers the last page it showed.

## Access

There is no login, the same as the game. Anyone with the address can open the editor. To keep casual visitors out,
set `ADMIN_PIN` near the top of the `<script>` in `showcase.html`. It is not real security, so don't put
confidential material on these pages.

## Data model (Firestore)

```
sc_pages/{id}    name, layout, theme, accent, font, eyebrow, title, subtitle, body, order, updatedAt,
                 before{img,label}, after{img,label}, orientation, textPos, start, sepia   (Before / After)
                 bg, align, dim, stats[{value,label}]                                      (Full-screen)
                 img, side, stats[]                                                         (Split story)
                 items[{img, caption}], feature                                             (Gallery)
                 items[{img, year, title, text}]                                            (Snapshots)
sc_images/{id}   data (compressed image as a data URL, < 1 MB), w, h, createdAt
```

Photos are stored in Firestore rather than Firebase Storage, so the project stays on the free plan. Deleting a page
or removing a photo also deletes photos that no other page uses.
