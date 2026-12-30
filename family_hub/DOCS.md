# Family Hub

A family dashboard for a wall touchscreen (designed for 14" 1920x1200 in Chromium kiosk mode) and for phones through the
Home Assistant sidebar: family chores and rewards, agenda, notes, device widgets, floor plans, cameras, a photo frame.
The interface is in English (default) and Romanian. Some labels quoted below are the Romanian ones.

## First run

1. Start the app and open **Family Hub** from the Home Assistant sidebar (admins only).
2. Open the settings (the gear: bottom-left on a wall screen). The first time, you are asked to create the parent
   PIN (6-8 digits). This can only be done from inside Home Assistant, never from the kiosk.
3. Optionally choose the language and your weather entity. No module has to be set up; unused ones can be turned off.

## Kiosk

Open `http://localhost:8100` in Chromium (kiosk mode) on the Pi. Admin actions on that port ask
for the PIN. After 10 wrong attempts from one device (30 from all devices together) the PIN is locked for 15
minutes, and each further lock is twice as long, up to 24 hours. Home Assistant shows a notification when that
happens. Paired screens and unpaired devices are counted separately. Options: `pin_max_attempts`,
`pin_lock_minutes`, `pin_lock_max_hours`. Setting a new PIN from the Home Assistant panel clears all locks.
Closing the admin sheet on the kiosk logs out, so the next person at the screen needs the PIN again.
An admin session also ends after 5 minutes without activity or when the PIN is changed; the screen
then returns to the PIN pad and says why.

The kiosk port only answers requests addressed to a local name: an IP address, `localhost`, a
single-word name (`homeassistant`), `*.local` or `*.home.arpa`. This blocks DNS-rebinding attacks
from web pages opened on your network. If you reach the kiosk port through another name (for example
`hub.example.net` on your own DNS), add it to the **allowed_hosts** option (host name only, no port).
Requests through the Home Assistant sidebar (Ingress) are not affected.

## HTTPS on the wall-screen port (optional)

Without it the PIN and the screen's cookie travel unencrypted on your network. You need a certificate in Home
Assistant's `/ssl` folder (for example from the Let's Encrypt app).

1. Set the `ssl` option to on (`certfile` and `keyfile` default to `fullchain.pem` and `privkey.pem`).
2. Add the certificate's host name to `allowed_hosts`.
3. Restart the app and open `https://<that name>:8143` on the screens (kiosk included).

With `ssl` on, port 8100 no longer serves the screens; the Home Assistant panel works as before. A screen opened under
a different name has to be paired again. If the certificate cannot be read, the HTTPS port stays closed and the log
says why.

## AI clients over MCP (optional)

AI assistants that speak MCP can read the agenda and device states and, if you allow it, add list items and
calendar events, propose layout changes and control approved devices. It is off by default.

1. Turn on HTTPS (above). A direct connection without it is refused.
2. Set `mcp_enabled: true` and restart the app.
3. In Family Hub, open Settings → System → AI / MCP, pick the permissions and create a token. It is shown once.
4. In the client, use `https://<name in the certificate>:8143/mcp` with the header `Authorization: Bearer <token>`.

To allow control, add the device types to `mcp_device_control_allowed_domains`, then approve each device in the
same Settings section. Approval is not based on friendly names alone: Family Hub applies safety checks based on the
Home Assistant domain and device class. Generic switches and relays remain unclassified unless an administrator
has physically verified that a specific binding is a non-critical switch and explicitly marked it safe. Check what
a device really powers before approving it; never approve a relay, valve, pump or other actuator just because its
name looks harmless. Changes to the layout wait for your approval there, and hidden items can be shown again.

The client must reach your Home Assistant host. Assistants that run in the cloud cannot reach a home network
address, and sign-in with OAuth is not supported.


- The browser never talks to Home Assistant directly; the app holds the only token.
- Only a fixed list of HA services will ever be callable from the UI (see `server/ha/allowlist.ts`).
- Back up `/data`: the app is included in Home Assistant backups (stopped while backing up).

## Devices

Devices live in **device widgets**: blocks on the screen, each with its own list (for example "Kitchen" with the kitchen
lights, a thermostat and the fridge temperature as a chart). In edit mode (pencil) every device widget has a **+** that
opens the Home Assistant search (by name, type and room; tap + / ✓ to add or remove, "Done" to go back), a pencil on
each item (icon, name, name on or off, a sensor as a value or as a chart with its period, "Remove from widget") and a pencil in
its title (name, look: tiles or icons, hide it from this page, delete the widget). A new widget comes from the "+" of arrange mode ("New device
widget": it appears on the page you are on) or from the widget itself (edit mode), which lists every widget with its items. The
tiles share their widget by themselves: they fill the block whatever its size (fewer, bigger tiles in a big block; a
tile shows less, e.g. one line, in a small one; when nothing fits any more the tiles scroll). The item pencil has a
**Size** choice (Auto, Small, Wide, Large) for one tile; Auto makes players and charts wide and thermostats and cameras
large. Icon widgets make their circles bigger when the block has room. A media player shows its cover over the whole
tile while something is loaded; without a cover it is a light tile with a coloured edge. The
same device may be in several widgets. Only what you add can be controlled from the dashboard, and only through a fixed
list of services (on/off/toggle, brightness, colour, set temperature, run scene, media playback / volume / source / radio, vacuum start / pause / stop / dock / locate). Sensors
and contacts can be added to show their value; they are never controlled. Locks, alarms and garage
doors are deliberately not offered. Anyone who can reach the kiosk port can operate the devices you
add, so add only what you are comfortable with everyone at home (and on the LAN) switching.

### Media players, cameras and robot vacuums

- **Media players** (speakers, TVs) show the cover and what is playing, with play / pause and next. Tap the tile for the
  full sheet: previous / next, volume and mute, the source (from the device's own list) and the **radio stations**.
  Radio stations are made in Settings → System → Home Assistant (name + stream address, `http://` or
  `https://`; two Romanian stations are there by default: Itsy Bitsy and Magic FM). Whether a speaker can play a given
  stream depends on the speaker.
- **Cameras** show a picture every 5 seconds; tap it for the whole screen, live when the camera supports a stream.
  Privacy: a camera added to a widget can be seen by **anyone at the wall or on your home network** (the kiosk port has
  no login). Add only cameras you are comfortable with everyone at home seeing, never indoor cameras of private rooms.
  Pictures are not stored.
- **Robot vacuums** show their state and battery; start / pause and back to base are on the tile, stop and "where are
  you?" in the sheet, plus (when the vacuum reports them) the map, **room cleaning** (Dreame: tap rooms, then "Clean the
  rooms"), suction power, consumables (brushes, filter) and problems (stuck, water tank) as alerts on the wall.
- **Media players** also get the playing position, shuffle / repeat, sound mode, "play together with" other speakers of
  the same system and, when an announcement voice is chosen in Settings → Home, a short spoken message typed at the
  wall. Music Assistant speakers play the radio stations through Music Assistant.
- **Cameras:** the item pencil links the camera's privacy switch, night vision and a sensor (person / motion / doorbell);
  when that sensor fires, the camera shows over the wall for one minute.
- **Camera view (NVR):** choose the cameras in Settings → Home -> Cameras (NVR) (switch them on in the order you
  want them). A camera button then appears next to the photo frame button: 1, 2, 4, 6 or 8 cameras per screen ("When
  it opens" in the same place chooses the first view; by default all cameras, up to 8); the arrows or a swipe show the next cameras, tap one to see it alone ("Grid" goes back).
  By default each camera shows a light picture refreshed about every second; the **HD** button (off each time the view
  opens) switches to live video at full size (up to 4 cameras on screen; with 6 or 8, full-size pictures). Live video is
  heavy for the cameras, Home Assistant and the Raspberry Pi, so turn it on when you need it. The view closes by itself after 30 minutes without a touch.
  Privacy: like the widget cameras, anyone at the wall or on the home network can see the chosen cameras.
- **Also:** scripts (next to scenes), purifiers / fans (speed, mode), watering valves (open for 5-30 minutes; Family Hub
  closes them itself), light effects (WLED), air quality with a short advice. A device that does not answer says for how
  long; Settings → Home lists them all. The device picker hides devices silent for over a week (one tap shows them).

## Home features (Settings → Home)

All optional; each block appears on the Home page once it is set up, and can be moved or hidden like any widget.

- Every entity choice here has a search field at the top of its list (name or entity id, diacritics optional).
- **Energy** and **Car** are widgets ("+" in arrange mode, any page). Their sensors are chosen from the widget's own
  pencil in edit mode, not here. Energy: solar, house use, grid, home battery, forecast; "plenty of sun: a good time for
  the washing machine". Car: battery, range, locked / unlocked, mileage. Without sensors the widget says so.
- **Physical buttons** (HA `event` entities): start the photo frame, next page, tick a chore, or open the cameras (NVR), optionally one camera alone: e.g. the doorbell press shows the gate camera full screen (it closes after 2 minutes without a touch). The camera must be in the NVR list (Settings → Home → Cameras (NVR)).
- **Virtual buttons** (Settings → Home): the same actions, started when an entity reaches a state (e.g. motion at the gate → the gate camera alone), optionally only if another entity is in some state and/or inside a time window (e.g. 22:00-06:00). They fire once when the condition becomes true.
- **Automatic ticks** (a sensor value ticks a chore, e.g. the toothbrush) are set in Settings → Family.
- **Robot vacuum on a floor plan**: in edit mode, "+" on a plan → Aspiratoare → the robot gets a robot-vacuum icon. On the wall, a long press (or a tap) on it opens its sheet: state and battery, start / pause / stop / back to base / locate, rooms, suction power, consumables and the map. The icon pulses while it cleans.
- **Photo frame widget**: the photo frame can also sit on any page as a widget (edit mode → Arrange → "+" → "Ramă foto"), moved and resized like the others. Its pencil chooses the border (none, discreet line, white mat, black, wood), how often the photo changes and whether the photo fills the frame or is shown whole. A tap opens the full photo frame. It is offered only while the photo frame is on (Settings → System → Modules).
- **Advent calendar** (Settings → System → Modules, off by default): a page with the month as a calendar and one door per day (default 1-24 December). A door opens only with a tap and only from its day on; missed days can be opened later. One calendar per child (or a shared one), a Home Assistant scene or script when a door opens, a reminder on the good-morning screen and the photo frame, and the page shows itself only around those days. The settings are in Settings → Family → Advent (month, days, who has a calendar and the door colour of each person, the scene, the season display); a door's text and icon are changed with a tap on the door in edit mode (default text "Surpriza zilei X"). The wall never receives the text of a door whose day has not come.
- **Full screen**: hold a page tab (or an empty part of the page) for half a second (there is no button for it): the page fills the screen without the clock / weather column and the tabs. Swipe still changes the page; the dots at the bottom show where you are. The X at the bottom right (or another long press) goes back. Each screen remembers it.
- **Modules** (Settings → System → Modules): Family, Agenda, Notes, Home, Cameras (NVR) and the photo frame can each be turned off. A module that is off disappears from the screen (page, widgets, settings tab, button actions); its data is kept. With the cameras module off the wall cannot show the NVR cameras at all.
- **Automatic ticks:** a sensor reaching a value ticks a chore (e.g. an Oral-B toothbrush: 120 seconds).
- **Phone notifications:** chosen phones with the HA app get "a chore waits for approval" (no child's name).
- **Announcements:** the voice engine used by the speaker sheets.

## Home page and floor plans

The Home page shows your device widgets and the floor plans (there is no separate Sensors page: sensor charts are
items of a device widget). After the update from an older version the devices become one widget (icons when you have
floor plans, otherwise tiles, with the scenes and thermostats in widgets of their own) and the sensor charts another.
Move, resize or hide every block in arrange mode.

Settings → Home → Floor plans -> *Import from Home Assistant* lists your dashboards that contain a
`picture-elements` card (the usual HA floor plan). *Import* copies the plan image (it must be in HA's `/local/`
folder, i.e. `config/www/`, and be PNG, JPEG or WebP: SVG is refused because it can contain scripts) and the
icons and values placed on it, at the same positions. Element types other than state icons, badges and labels,
locks/alarms/covers and hidden or configuration entities are skipped (the import tells you how many).
Afterwards the plan belongs to Family Hub: changes in HA are not synced. On the Home page, with the edit pencil
on, drag an item to move it, tap it to change its icon, value, look, rotation or tap action, or tap `+` to add a
device or a sensor value. With at least one plan, the devices of the Home page show as a row of icons above the
plans (tap: on/off; the name under a dimmable light opens the dimmer).
Devices on a plan with a tap action can be switched from the wall like devices in the list (same allowlist; TVs
and media players only on/off). Plan images show the layout of your home: they are stored in `/data/plans` and
so are part of Home Assistant backups; deleting a plan deletes its image.

## Family, chores and rewards

Settings → Family: add the children (first name or nickname, age 3-18, colour, avatar), the chores and
the rewards. Children up to 7 get a simpler, icon-first layout (changeable per child).

- **Chores** have fixed points (1, 2, 3 or 5), a part of the day and the days of the week. Who does
  it: one person, everyone separately, taking turns (daily or weekly), or "first one to do it"
  (shown under *Anyone / Bonus*).
- **On the wall** a child taps the chore when done. Tapping a done chore twice undoes it (same day).
  Chores that need approval show an hourglass until a parent approves them with the PIN.
- **Points** can only be earned (no penalties) and are kept in an audit log (Settings → Family ->
  History). A streak is the number of days in a row with all of that day's chores done; 3 and 7 days
  give a small bonus.
- **Rewards** show progress on the child's card. When the points are reached the wall celebrates
  (optionally running a Home Assistant scene); spending them needs the parent PIN.
- **Home Assistant:** with MQTT available, each person appears as a device with points, streak and
  chores left; events `family_hub_chore_completed`, `family_hub_reward_reached` and
  `family_hub_reward_redeemed` are fired for your automations. Settings → System → Home Assistant -> MQTT turns it off
  (and removes the sensors).
- **Privacy:** only first names/nicknames, an emoji, a colour and children's ages are stored. Deleting
  a person removes their data and chore history; the points log keeps only an anonymous number.
  Remember that `/data` is part of your Home Assistant backups.

## Backup and restore

Settings → System → **Backup and restore** (from Home Assistant, on a phone or computer):

- **Download backup** saves one `family-hub-backup-<date>.json` file with everything Family Hub keeps: settings,
  devices, the family, chores and points history, rewards, countdowns, calendar links, sensors, alert rules, floor
  plans (with their images) and the post-it look. It never contains the PIN. Notes, the shopping list, the calendar
  and the thought of the day live in Home Assistant and are part of Home Assistant's own backups.
- **Restore from file** shows what the file contains, then (two taps) replaces all Family Hub data with it. A file
  that is not valid changes nothing. The PIN stays as it is now. Before restoring, the current state is saved on the
  server in `/data/backups` (the last 3), so a wrong restore can be undone by restoring that file.
- The file contains family data (first names, chores, points, floor plans of the home): keep it private.

## Agenda, notes and countdowns

Settings → Family → Calendars: for each Home Assistant calendar choose in its dropdown whether it is shown and whose it is (a family
member, or the shared "Family"; Local Calendar works best). Events and countdowns are added and edited on the Agenda
page itself, in edit mode (not in Settings). The To-do lists are found automatically: the shopping list is
HA's "Shopping list", the thought of the day "Gândul zilei"; only the post-it list can be changed, on the Notes page in
edit mode (dropdown next to "Notițe").

- **Events for anyone.** A new event can be for any family member. If that person has no calendar of their
  own, it goes into the shared calendar and its description is set to `family-hub:member=<number>` so the
  wall knows whose column it belongs to (only the number, no name). Do not keep your own notes in the
  description of events you edit from Family Hub: editing replaces it.
- **Countdowns** count down to a day, or to a time of day shown in hours, minutes or seconds. An event can
  also be counted down to (choose the unit in the event form): it stays one calendar event, marked with
  `family-hub:countdown=<unit>` in its description, and events up to 120 days ahead are counted down to.
- The add buttons for events and countdowns (calendar and timer icons) appear on the Agenda page while the
  pencil (edit mode) is on.
- Dates and times are chosen by touch: **Today**, **Tomorrow** or another day from a month view, and the hour and
  minutes with + / − (5-minute steps). Moving the start of an event moves its end with it.
- The **Next up** card also lists the next few events ("Then"). Two copies of the same event (same person, title and
  times, e.g. a calendar synced twice) are shown once. If holidays appear twice in two languages, unlink one of the
  holiday calendars in Settings → Family → Calendars.

- **Shopping list and notes are Home Assistant To-do lists.** The shopping list is HA's "Shopping list"
  and the post-its are a Local To-do list called "Notițe", which Family Hub creates once in Home Assistant if it
  does not exist (this needs a token with admin rights). Items added, ticked or renamed in the HA app (or by a
  voice assistant) appear on the wall right away, and the other way round. Settings → Family → Calendars → To-do lists
  chooses other lists. Only which notes are pinned is kept by Family Hub; the texts live in Home Assistant
  (and in its backups). Notes kept by an earlier version of Family Hub are not copied over.
- **On the wall** the Agenda page shows what is next, the next days per person and the countdowns.
  The Notes page shows the shopping list (tap to tick, no PIN) and the notes as coloured post-its; a
  pinned note (📌) also appears on the photo frame.
  In edit mode each post-it can be made bigger or smaller with its bottom-right corner, down to the smallest size its
  text still fits in; tapping a post-it opens its editor (text, colour, fold, pin, delete). These choices stay in
  Family Hub (no text).
- The **pencil** next to the lock (bottom left; on phones in the bottom bar) turns on editing, and turns red
  while it is on; on the wall it asks for the parent
  PIN. Then you add, change and delete shopping items, notes and calendar events right on the dashboard.
  Tap **Done** when finished; it also switches off by itself after 5 minutes without a touch.
- In edit mode every page shows ⠿ handles: drag them to change the order of family members, shopping
  items, notes, sensors and device tiles.
- Without editing, anyone can tick shopping items and look at event details.
- **Privacy:** only the event title and times are read from or written to Home Assistant; descriptions,
  locations and attendees are ignored. Notes and countdowns stay in the app database (and backups);
  bought items are removed after 7 days. Do not write addresses or phone numbers in notes.


**Moving post-its.** In edit mode drag a note by its grip (⠿, top right) anywhere in the Notes block; the others step
aside, and a note dropped over another swaps places with it. Notes always slide up to the one above them, so when the
sizes do not add up only a small gap stays between them (also after a note is deleted). The order you see is also the
order in the Home Assistant list. With a keyboard: arrows on the grip.
## Arranging the screen (edit mode)

Tap the pencil (the wall asks for the parent PIN): now items can be added, edited and reordered inside the blocks.
To change the arrangement itself, tap the **arrange** button that appears next to the pencil. Every block on the screen
(clock, weather, thought of the day, alerts, page tabs, lock/pencil and each part of a page: family columns, bonus
chores, next up, countdowns, agenda columns, shopping list, notes, device icons, each floor plan, sensor charts, scenes,
thermostats) gets a move handle (top left), a resize handle (bottom right) and a hide button (crossed eye, top right;
not on the tabs and the lock/pencil). While arranging, the blocks themselves do not react to taps. Drag them with a finger or the mouse, or focus a handle and use the
arrow keys. Blocks in the way step aside. The clock, weather and the other shared blocks keep their place on every
page. Inside blocks, the ⠿ handles reorder chores, scenes, thermostats, agenda columns and page tabs.
**Fill the space:** in arrange mode the "Umple" button grows the blocks of the page once over the empty space next to
them (the clock, weather and the other shared blocks stay as they are).
**Widgets:** every block is a widget. Hiding one gives its room to the other blocks of that page (the clock, weather
and alerts are hidden on every page at once). The "+" button (arrange mode) or the "+" button lists
all widgets per page, also the empty ones (e.g. countdowns, energy): turn them back on, or show a block of another page here too (for example the family members on
the Notes page; it shows the same data). An empty block says so and offers "Adaugă", which turns edit mode on. In edit
mode a device tile, thermostat or scene is edited by tapping it (dashed frame, pencil badge). The alerts block and the
thought of the day give their room to the others while they have nothing to show. There is no reset button on the wall: blocks are moved back by hand, or a backup with the wanted arrangement is restored. The clock fills whatever block you give it, down to one row: in a wide, low block the date moves next to
the time. The arrangement is saved once and used by every screen; phones
show the blocks one under the other.

## Hiding names

Every device and every sensor chart can be shown without its name (just the icon, the value or the chart): tap the eye
next to it in the widget itself (edit mode), or, in edit mode, tap the item's pencil (an icon: tap the icon) and switch
"Name under the icon". In edit mode a hidden
name is shown struck through so you can still find it; screen readers always get the name.

## Settings

General is one row per setting: language, **12 or 24 hours**, theme (dropdown), **accent colour** (8 swatches: the
colour of devices that are on, focus rings and alerts), time zone; then what is on the screen (thought of the day, photo
frame with its delay, interval and night window) and Home Assistant (weather entity, MQTT). Things that are added on the
dashboard itself are not repeated here: device widgets and their items, widgets per page (pencil -> arrange -> "+"),
events and countdowns. The other tabs: Family, Agenda (calendars), Alerts, Floor plans (import), Home (see "Home features").

## History (long press)

Like in Home Assistant, hold a device or a value for half a second to see its history: device tiles, the icons in a
widget's icon row, items and rooms on a floor plan (a room shows its temperature sensor) and the charts. A number shows
as a chart (1 h, 24 h, 7 days, 30 days: the period is chosen in that window only); a door, a motion sensor or a light
shows its last changes with how long each lasted (the first time the window opens from a tap it reminds you of the long
press). A long press never switches the light. Things that have nothing to
switch (a sensor tile, a value on a plan) open the same window with a plain tap. Only what is already on the wall has a
history here; cameras do not.

## Block titles

In edit mode (pencil) every widget has the same small pencil (page blocks next to their title; the clock, weather,
thought of the day and alerts in a corner; device widgets have their own pencil with the same hide button). It opens
"Edit widget": an optional name (empty = the usual one, e.g. "Cumpărături") and whether the title is shown on the wall,
the widget's own settings (clock: 24 / 12 h and the second zone; weather: the weather entity; energy / car: the sensors),
and "Hide the widget" (from this page; the clock, weather, thought and alerts from every page). Blocks without a title
of their own (family members, Next up, countdowns, agenda columns) get a title row only when you switch it on.
"Default title" undoes it. A hidden widget comes back with "+" in arrange mode.

## Pages

The page tabs sit in one bar at the top (on phones at the bottom). Swipe left or right anywhere on the screen to go to
the next or previous page (rows that scroll sideways, like the sensor charts, keep their own swipe). In edit mode (pencil):
- drag a tab by its grip to change the order;
- tap the current tab (it shows a small pencil) to give it another name or icon; "Original name and icon" undoes it;
- "+ Page" creates a new page (name + icon, up to 8). It opens at once in arrange mode with the widget list: turn on what
  it should show (clock, weather, shopping, agenda, devices, plans...; the same data as on their own pages). A page you
  created can be deleted from the same window (two taps); its widgets stay on the other pages.

## Thought of the day

Under the weather card the wall shows one short, encouraging thought per day, written for children. The texts live
in Home Assistant as the To-do list **"Gândul zilei"**: Family Hub creates it once and fills it with 60 fixed texts in
the family language. Edit, add or delete them in the HA app (To-do lists); a ticked item is skipped. The thought
changes at midnight. Turn it off in Settings → Screen → On screen.
The list is part of HA backups like the other To-do lists.

## Sensors and alerts

Sensor charts (last 24 hours, tap and drag on the chart to read one hour; up to 24) are items of the device widgets:
add a sensor with the widget's **+**, then its pencil -> "Chart" and the period (15 min … 30 days) (a widget that holds only charts adds sensors as
charts directly). Only sensors with a unit can be charted; diagnostic and hidden ones (Zigbee link quality and the like)
are never offered. Settings → Home → Alerts holds the alerts. Alerts are rules you write:
pick an entity, a condition (state is, above, below, attribute is), how long it must last, a message and
the importance. The app checks them itself (no Home Assistant automation needed). Alerts appear above
the dashboard; "OK" hides one. "Hide when it passes" removes it automatically when the condition ends.

- **Privacy:** only the sensor's name, value, unit and hourly values reach the screen; alert messages are
  what you typed. Keep them short and without personal details.

## Photo frame

Put photos (JPEG, PNG or WebP; sub-folders are fine) in the Home Assistant media folder
`family-photos` (Media -> Local media, or the `media` share). After a few minutes without a touch the
wall screen shows them full-screen with the clock, date, weather, the first sensors, pinned notes and
alerts marked "show on the photo frame". The photo button after the pencil starts it at once. Touch
anywhere to return. Settings → Screen → On screen sets the delay, how often the photo changes and the night window in
which the screen is dimmed. Developers can draw a set of test photos (abstract landscapes, no people) with
`cd app && npm run dev:photos` (into `app/.dev/photos`, the dev stack's photo folder).

- **Privacy:** the app only reads that folder. Photos are resized on the Pi into a temporary cache
  (not into backups), location/EXIF data is removed, and file names are never shown or logged.

## On-screen keyboard, phones and palettes

- The wall screen has its own keyboard (with ă â î ș ț). It opens when you touch a text field; "Gata/Done"
  closes it. Names, titles and notes can now be typed on the wall too (Admin needs the PIN).
- From a phone (Home Assistant app -> Family Hub) the layout becomes one column with navigation at the
  bottom: the pages swipe sideways, settings and the pencil always stay at the right.
- Settings → Screen → Look and language → Palette: light, night, warm, high contrast.

## Small helpers on the wall

- **Points**: tap a member's points or goal to see the points history, every reward and how many points are left.
  After a tick a 5-second "Anulează" toast undoes it. Later parts of the day are folded into one row.
- **Agenda**: in edit mode choose "Pe membri" or "Pe zile" (the coming 7 days). Overlapping events get a ⚠ mark;
  "Urmează" says "peste 25 min" when the next event is close. Stored countdowns disappear the day after.
- **Notes**: a post-it can have a "până la" date (needs a To-do list with due dates, e.g. Local To-do); it fades
  after that day. When adding to the shopping list, recently ticked items are offered again.
- **Floor plans**: the full-screen button shows one level on the whole screen. In edit mode the floor-plan button
  adds a **room** (name, temperature / humidity sensor, place on the plan); tapping a room asks before turning off the
  lights placed inside it. Motion, door and window sensors pulse while they are on.
- **Device widgets**: a chart shows its period as a small label in its bottom-right corner (15 min … 30 days; chosen only in the item
  sheet in edit mode, not on the wall); counters show bars for 7 / 30 days; alert thresholds are dashed lines. With two or more lights the widget gets
  an "all lights" button. Thermostats can have up to 3 preset temperatures (item sheet). Media players show what is
  playing (read only: volume and sources stay out of Family Hub).
- **Weather / clock**: tap the weather for the hours and the next days; tap the clock for a second time zone
  (Settings → Screen) and a kitchen timer that rings on the wall (nothing is stored). The time left counts down every second under the clock
  and, small, in the corner of the photo frame; when it rings the photo frame closes so the notice is seen.
- **Thought of the day**: "Alt gând" shows another one (today, on this screen); the heart keeps favourites in this
  browser only.
- **Alerts**: with nothing active, "Alerte recente" lists the last 10 closed alerts (forgotten on restart).
  Settings → Home → Alerts: search the entity list and "Testează" a rule against the current state before saving.
- **Settings**: night theme between the night hours, "Bună dimineața" on the first touch after the night,
  back to the first page after N idle minutes, photo frame albums (sub-folders of the photos folder) and "În această zi"
  (photos taken on this day in earlier years, from the photo's own date; GPS is never read).
  A tap on the photo frame shows "Înapoi la panou" / "Poza următoare" for 3 seconds.

## Wall screen setup (Raspberry Pi, Home Assistant Supervised)

Not yet tested on the Pi: treat as a starting point. Run the browser on the Debian host as a dedicated
user without sudo, full-screen with `cage` (a minimal Wayland kiosk compositor):

```bash
sudo apt install cage chromium fonts-noto-color-emoji   # emoji font: avatars and chore icons are emoji
sudo useradd --create-home --shell /usr/sbin/nologin kiosk
```

`/etc/systemd/system/family-hub-kiosk.service`:

```ini
[Unit]
Description=Family Hub wall screen
After=systemd-user-sessions.service network-online.target

[Service]
User=kiosk
PAMName=login
TTYPath=/dev/tty1
StandardInput=tty
Restart=always
ExecStart=/usr/bin/cage -s -- /usr/bin/chromium --kiosk --incognito --no-first-run --noerrdialogs \
  --disable-translate --disable-features=Translate --overscroll-history-navigation=0 --disable-pinch \
  --check-for-update-interval=31536000 http://127.0.0.1:8100/

[Install]
WantedBy=graphical.target
```

`sudo systemctl enable --now family-hub-kiosk`. Port 8100 is the app's kiosk port (App ->
Configuration -> Network). `--incognito` keeps nothing on disk; there is no login on this port, and admin
actions need the parent PIN.

**Security:** do not use `--remote-debugging-port` and do not run Chromium as root. Anyone in the house can
operate the devices you put on the wall; only add safe ones (locks, alarms and garage doors are refused
anyway).



## App deployment, updates and recovery

### Network exposure

| Access path | Host port | Notes |
| --- | ---: | --- |
| Home Assistant Ingress | Managed by Supervisor | Sidebar access; available to Home Assistant administrators |
| Direct HTTP | 8100 | Wall-screen access on a trusted LAN; this listener is not an Internet-facing login service |
| Direct HTTPS | 8143 | Optional direct wall-screen access when `ssl` is enabled and the certificate is readable |

Do not forward ports 8100 or 8143 from your router to the public Internet. For remote access, use a properly secured Home Assistant deployment or a separately secured VPN/reverse-proxy design. A parent PIN does not replace network isolation.

When HTTPS is enabled, the app reads the configured certificate and key from Home Assistant's read-only `/ssl` mount. Keep the private key there; do not copy it into application settings, issue reports or logs. Home Assistant Ingress is not switched to this direct HTTPS listener.

### App options

- `log_level`: `debug`, `info`, `warn` or `error`. Use `info` for normal operation.
- `allowed_hosts`: additional hostnames accepted by Host validation. Enter hostnames only, without scheme or port; do not use broad wildcard entries.
- `ssl`, `certfile`, `keyfile`: enable and configure the optional direct HTTPS listener. The defaults are `fullchain.pem` and `privkey.pem`.
- `pin_max_attempts`, `pin_lock_minutes`, `pin_lock_max_hours`: configure the existing escalating PIN lockout policy. Keep lockout enabled.
- `trusted_proxies`: explicit proxy IP addresses trusted for forwarded headers. Leave empty unless you operate a known reverse proxy; never trust arbitrary client-supplied forwarded headers.
- `mcp_enabled`: MCP is opt-in and disabled by default. Enable it only when you intend to configure client credentials and review each client's scopes.
- `mcp_dashboard_allowed_domains` and `mcp_device_control_allowed_domains`: separate MCP dashboard-read and device-control domain policies. Keep device-control permissions narrow; domain eligibility does not itself approve a particular device.
- MQTT is an optional Supervisor service request (`mqtt:want`). It is not a requirement to expose an MQTT broker publicly.

The app receives the Home Assistant API token through the Supervisor because `homeassistant_api` is enabled. Server-side application allowlists limit intended operations, but they do not reduce the authority of that token if the app process is compromised. Media and SSL mounts are read-only.

### Updates and rollback

1. Before a significant update, create a Home Assistant backup and include the Family Hub app.
2. Confirm that the backup completed before applying the update.
3. After the update, start Family Hub and verify the dashboard and expected household data.
4. If recovery is required, restore the pre-update Home Assistant backup and include Family Hub in the restore selection. Do not manually edit the installed app version or replace files inside `/data` to attempt a downgrade.

The app declares cold backup behavior. Supervisor stops the app during its backup so the SQLite database is not copied while the application is writing to it. Persistent Family Hub state is stored in `/data`; keep the app selected when making a backup intended to restore Family Hub.

### Build provenance and supported architectures

The app supports `aarch64` and `amd64`. Each version is built from the matching stable `v<version>` tag in the Family Hub application repository. The optional `FAMILY_HUB_COMMIT` build argument pins the expected source commit; if set, the build fails when the tag does not resolve to that exact commit.
