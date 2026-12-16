# Nowhingness Mockups: first version

A mockup maker that runs in your phone's browser. Pick a piece from your gallery, choose a scene and a size, and save the result to your phone. Nothing is uploaded: the images never leave your phone.

## What it does

- **14 scenes, all drawn in code** (no stock photos, so there are no licence issues): Framed on wall, Dark room glow, Phone screen, Galaxy Ultra (with S Pen), Gallery (with a wall label), Taped poster, Desk print, Tablet, Laptop, Desktop monitor, T-shirt, Mug (art wraps around the curve), Tote bag, Clean border. Products have a colour choice (Auto, White, Black, From art).
- **Photo-real products** (Version 41): the T-shirt (white, black, heather grey, navy, sand), mug, tote (natural, black, navy, sage) and phone case (Version 43) are real 3D renders made in Blender (scripts in tools/product-renders). Your art is mapped onto the print area with the render's own folds, light and gloss. "From art" colours still use the drawn versions.
- **Print scenes** (Version 43): "Framed on wall" is a 3D living room with a sofa, and "Gallery" a lit gallery wall with a museum label (your title). Frames come in black, white and oak, with a mat, in portrait or landscape to match your art. Frame "None" uses the drawn versions.
- **Reels** (Version 43): Brand tab, Reel. Makes a 9:16 video (6, 9 or 12 s) from your scene: scene, full piece and close-up with crossfades, a slow zoom, or a slow pan. Saves as MP4 in Chrome on Android (WebM on browsers without MP4 recording). It records in real time, so keep the app open.
- **Phone screen dressing** (Version 36): on the phone, Galaxy and upright photo scenes, choose Wallpaper only, Lock screen (date, big clock, status bar) or Home screen (date and weather, two rows of app icons, a dock). Home screen icons can be Colourful (bright tiles in iOS style, Version 38), Glass, Solid, From art (tinted with the art's colours) or Outline. Icons & text (Version 37) can be Auto (picked from the art's brightness), Light for dark wallpapers or Dark for bright wallpapers. The icons are generic line drawings, not real app logos.
- **Art size slider** makes the piece bigger or smaller in any scene.
- **Device screens are filled by default.** Drag the preview to choose which part of the art shows. The phone turns sideways for landscape art. Switch off "Fill the screen" to show the whole piece instead.
- **4 sizes:** Instagram 4:5, Square, Story/Reel and Twitter/X 16:9. **Save quality** is High (2×) by default: 2160×2700, 2160×2160, 2160×3840 and 3200×1800, so large art (2–3k) keeps its detail. Standard saves at 1080 wide (1600 for X).
- **Carousel set:** saves 3 slides in one go: the full piece on a clean border, a close-up detail (tap the small picture to choose where, and use the slider to zoom), and the scene you chose.
- **Batch:** pick several pieces at once. Each piece gets a carousel (with an automatic close-up of its busiest area), the scene you chose, an auto title and a caption. Then you save all the images in one tap and copy each caption, or save all the captions as a text file.
- **Branding:** a "NOWHINGNESS" signature you can turn on or off, in three styles (CAPS, Script, mono) and three positions. If something in the scene is under your chosen spot, it moves to the nearest clear spot. Your choices are remembered.
- **Colours come from your art.** The "Auto" wall, the phone background and the dark-room glow use colours taken from the piece.
- **My photo:** pick a photo of your own wall, desk or screen, then drag the 4 pink corners to place your art in it with real perspective. It has an optional frame and a slider that lets the photo's light show on the art.
- **Photo templates (from your FrameForge):** tap **📷 Make a scene from your own photo**. Your art goes onto every screen. Pick a photo of a real phone, laptop, TV or wall: it finds the screens (drag the pink corners to fix them), **2. Hands** lets you paint fingers so they stay in front, and **3. Look** sets reflections, shine and colour. Tap **Use this scene** and you're back in Mockups with your art and the new 📷 scene selected. It works with every size, the signature, carousel and batch. **Edit corners & hands** or **Delete** appear when a 📷 scene is selected. Saved only on this phone.
- **Caption & hashtags:** builds an Instagram or X caption from your title, mood and the app you used, plus a call to action. With Gemini on, it also adds a short explanation of the piece (you can switch this off). It picks 5 specific hashtags (Instagram's limit since Dec 2025), shuffled so that recently used ones come last. It also has one-tap copy and a simple weekly posting plan. It works offline, with no AI service.
- **Suggestions from your picture:** when you pick art, the app reads its colours, brightness, glitch bands or streaks, mirror symmetry and amount of detail. From that it suggests titles you can tap, picks the style, and chooses hashtags that match (for example #pixelsorting for glitch bands, or #monochrome for black and white). It can't recognise objects or faces, only colour and texture.
- **People and objects:** a free object detector (Google MediaPipe, runs on your phone) spots people and some objects. Photos of people, places or nature get photo-style titles, captions and hashtags. The **Subject** choice (Auto, Art, People, Place, Nature) corrects it when it guesses wrong. It can't read text or recognise who someone is. It needs the hosted site, because opened as a local file it uses colours only.

## Layout (Version 24)

- The preview stays at the top while you scroll. Tap ⤢ to make it bigger.
- Tidier phone layout (Version 39): the preview shrinks while you scroll the settings, the tabs and settings stay hidden until you pick art, My looks only shows on the Scene tab, rows with many choices list them under their name, and the hints are shorter.
- Four tabs under the preview: **Scene** (scenes, size, look), **Brand** (signature, carousel), **Caption**, **Batch**. The app remembers your last tab.
- Scenes show as a grid of small previews with your own art.
- In Caption, the title and ✦ AI titles come first.

## Screen finding (Version 25)

- **Find screens** now works on phones lying flat on a table, at steep angles, sideways, and on tablets. It puts the art on the lit display, not on the black border or the phone body, and it covers status bars and app headers too.
- Portrait art goes along the phone's long side, even when the phone lies sideways in the photo.
- **Snap to edges:** drag the pink corners roughly onto the screen corners and tap it. It first looks for a found screen near the corners (and keeps your corner order), otherwise it fits to the straight edges nearby. A thumb over the edge is fine; a hand covering a whole side is not, so place those corners by hand.
- Clay (all-white) renders and light phones: it finds the phone outline, then the faint screen line just inside it, so the art sits on the screen (Version 26).
- Dark renders and blank screens: it also looks for four long straight edges around a smooth area, so dark-on-dark clay mockups, lighting gradients and overlapping phones work (Version 28). Flat patches stuck to a screen's side (its shadow) are not counted as extra screens.
- When a phone lies on top of another, the front screen's faint top edge can be lost and the back phone's edge used instead. If camera rings or other parts sit between that edge and the smooth screen, the side is pulled in to the real screen edge (Version 29).
- Screen edges follow the glass: a curved glass edge (smooth shading out to the outline) is covered to the outline, while a flat bezel or frame border (a sharp line) is left showing (Version 30).
- Product mockups on a plain backdrop (phone with an app or photo already on its screen, light or dark): the phone is cut out against the backdrop, its side walls peeled off, and the screen taken as the face inside its bezel (Version 31).
- Camera hole: if the photo shows the phone's own punch-hole, the cut-out is drawn exactly there (and upright art puts that end at the top). Moving the hole's position slider goes back to the centred hole.
- Plain screens are also grown from the inside out: every side walks outward to the first straight edge and lines are fitted through those points. This catches front-on phones on busy textures and white phones on white walls (Version 32).
- 👆 Tap a screen: tap the button, then tap inside any screen in the photo, and the selected frame is fitted to it (Version 32). Snap to edges uses the same method from the middle of the pins.
- A switched-off black screen on a black table can still be missed. Place the corners by hand, then tap Snap to edges.

## Looks and feed preview (Version 27)

- **My looks** (above the tabs): tap **＋ Save this look** to keep your scene, size, quality, wall/frame/border/product colours, art size, signature and caption settings (platform, app, call to action, hashtag place, explanation) under a name. Tap a look to switch to it. The look you're on is highlighted. **Edit** lets you rename, update or delete looks. Your art, title, mood and subject are never changed.
- **Feed** tab: a 3x3 Instagram-style grid (3:4 tiles) with your next post on top. Choose whether the grid shows this scene or the carousel's first slide. **＋ Add my recent posts** (pick them newest first) fills the rest. **✓ I posted this one** adds the current post. Tap a tile to move it or remove it. Kept on this phone only.

## Putting it on your Android phone

**Option A (recommended): free web link, installed like an app.**
After it's hosted (for example on GitHub Pages or Netlify, both free), open the link in Chrome, tap ⋮ and then **Add to Home screen / Install app**. It opens full screen and also works offline. *Not done yet: this needs your OK, because the page would be public (your art would not be, since nothing is uploaded).*

**Option B: open the file directly (no hosting).**
1. Copy the whole `mockup-maker` folder to your phone (USB, Google Drive, and so on).
2. Open **Files**, find `index.html`, and open it with **Chrome**.
3. Bookmark it. (This can't be installed as an app, and some Android versions won't open local files in Chrome. Use option A if that happens.)

## Saving images

Tap **Save image** or **Save carousel (3)**. A preview opens:
- **Save to phone** puts the JPGs in Downloads, and they show up in Gallery / Google Photos.
- **Share** sends them straight to an app such as Instagram, X or Drive.

## Tested

Tested in Chromium emulating a Pixel 7: every scene in every size with portrait, landscape and square art, the carousel export (3 files at the correct pixel sizes), settings being remembered after a reload, and offline install when hosted. There were no errors. It has not been tried on your actual phone yet.
