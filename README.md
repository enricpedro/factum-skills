# Factum Skills

<p align="center"><img src="assets/factum-skills-banner.png" alt="Factum Skills: Appeal Maker, Reviewer View and AdsPower Check, free Claude Code skills by Factum Club" width="100%"></p>

Free Claude Code skills from **[Factum Club](https://factumclub.com)**, for people who run YouTube
channels. Made by Enric ([@enricpedro](https://x.com/enricpedro) on X).

| Skill | Use it when | Install |
|---|---|---|
| [**Appeal Maker**](#appeal-maker) | a channel was rejected, suspended or demonetized for reused, generic / repetitive or unsatisfying content, and you want to appeal | `/plugin install appeal-maker@factum-skills` |
| [**Reviewer View**](#reviewer-view) | you want to see your channel the way Google's patent describes the human reviewer's screen, before YouTube looks at it | `/plugin install reviewer-view@factum-skills` |
| [**AdsPower Check**](#adspower-check) | you run each channel in its own [AdsPower](https://www.adspower.com/share/factum) profile and want to know the profile looks like one ordinary device before you open it | `/plugin install adspower-check@factum-skills` |

Add the marketplace once (every skill comes from it), inside a Claude Code session:

```
/plugin marketplace add https://github.com/enricpedro/factum-skills.git
```

Or from a terminal: `claude plugin marketplace add enricpedro/factum-skills`. Then install the skill
you want with the command in the table, and restart Claude Code (or run `/reload-plugins`).

**Updates:** run `/plugin marketplace update factum-skills`, or turn on auto-update once: `/plugin` >
Marketplaces > factum-skills > Enable auto-update.

---

## Appeal Maker

<p align="center"><img src="assets/appeal-maker-banner.png" alt="Appeal Maker, a Claude Code skill by Factum Club" width="100%"></p>

**A Claude Code skill for YouTube monetization appeals.** Made by Enric
([@enricpedro](https://x.com/enricpedro)) and shared free by
**[Factum Club](https://factumclub.com)**.

Your channel was rejected, suspended or demonetized for **reused content**, for **generic /
repetitive content** or for **unsatisfying / off-putting content** (the last two are branches of
"inauthentic content")? This skill makes Claude:

- **pick the right route** with you: appeal now (Option 1) or edit the channel and reapply after 90
  days (Option 2), with YouTube's official rules and honest odds, and protect your other channels
  while the suspension lasts
- build the **appeal video script** (under 5 minutes), with the exact screen to show at every moment
- build a **Google Drive folder** of reviewer-ready docs: channel bible, production rules, one doc per
  episode, a side-by-side comparison (reused), a 10-episode range grid plus your variety rules
  (generic / repetitive) or 3 to 4 story arcs plus how you keep pictures, words and faces consistent
  (unsatisfying / off-putting), and an **annotated script** that shows every image and on-screen card
  on the line where it appears
- build a **Who does what** page: every production step split between you, your AI tools and your
  automation, with a dated record of each step a person really does, because "no visible human hand"
  is one of the most reported triggers
- make the kit readable for a **reviewer in another country**: the appeal video in one of the 15
  languages YouTube reviews appeals in, an English caption file on every appeal video, English
  summaries on the docs of channels in other languages, and plain words in every doc
- prepare the **media** you show on screen: voiceover MP3, frames, cards, a **layers demo** of your
  edit, a chapters-and-facts cut
- suggest **new titles and thumbnail briefs** for your videos when your rejection is generic /
  repetitive (one title formula and one thumbnail layout are the most reported trigger) or unsatisfying
  / off-putting (bait titles built on humiliation, a test or a hidden identity), and leave them alone
  when it is reused content, where they are not the issue
- write the **title and description** for the unlisted appeal video
- tell you **how to avoid the same rejection next time**: what triggered it on your channel, the
  production rules that prevent it, and the trade-offs that are yours to decide

**What to expect.** For **reused content** the method is proven: 3 appeals, 3 channels monetized. For
**generic or repetitive content** appeals rarely win for story and narration channels (ours lost 3 of 3,
with the creator on camera and with a digital host alike, and no public win was found in about 12 cases).
It is really hard to win: **if you have won a generic or repetitive appeal, please reach out**
([@enricpedro](https://x.com/enricpedro) on X, or an **Appeal outcome** issue here); what worked for you
can go into the skill for everyone. For **unsatisfying or off-putting content** appeals do win: a
public step-by-step guide from creators who won theirs (Dec 2026) is built into v1.3 (the newest and
most viewed videos explained, what a viewer gets from the channel, the whole making-of on screen). For generic or
repetitive, the realistic route is a cleaned-up, varied catalogue and a reapply after 90 days; the skill
tells you so and helps with both. A failed appeal costs you no reapply time.

It works with any niche and any production method: video editor, AI video tool, human editor or your
own automation. It never asks you to tell YouTube anything untrue.

### Appeal Maker: what's new

**v1.3.0 (2026-12-08)**

- **The newest and the most viewed are always in the appeal.** Reviewers look at those videos whatever
  the appeal shows, so the appeal checks them first and then uses and explains them. A problem found in
  one of them comes to you before anything is built (fix it or explain it). It is never quietly swapped
  for a cleaner episode.
- **Chapter 1 names the decision and asks for a review** in its first lines, using YouTube's own name
  for the policy. It then says what a viewer gets from an episode. On an unsatisfying or off-putting
  rejection it adds one plain line that the stories are not made to shock or mislead (only when that
  is true).
- **New thumbnail step:** the skill asks how you make your thumbnails (any tool, how many options, who
  picks) and shows the options and the pick for one or two videos. If you make only one, it says so.
- **Real screen recordings instead of stills:** the layers demo is the timeline actually playing, and
  any tool shown is opened and recorded. On a Mac, Claude can record it once you grant Screen Recording
  to your terminal app; otherwise you record it with your own recorder.
- Track record updated: generic or repetitive is now 0 of 3 for this method. It is really hard to
  win; if you have won one, please reach out (see "What to expect").

**v1.2.1 (2026-11-26)**

- **Reviewers abroad, by YouTube's own rule:** the appeal video must be narrated in one of 15 supported
  languages (Arabic, Bengali, English, French, Hindi, Indonesian, Japanese, Korean, Mandarin,
  Portuguese, Russian, Spanish, Thai, Turkish, Vietnamese) or carry English subtitles that are not
  auto-generated. Every appeal video now gets an English caption file written from the script; a
  channel in an unsupported language (German, Italian, Dutch, Polish...) is narrated in English. Docs
  keep an English summary, the description comes in both languages, and every kit drops internal
  jargon. Captions in all 15 languages are not added on purpose: nobody can check every claim in them.

**v1.2.0 (2026-11-26)**

- New **Who does what** doc and a 15-second beat in the appeal video, for every rejection type: each
  step split between a person, AI tools and automation, with a dated record of the human steps. It
  never makes the human part look bigger than it is; if it is thin, the skill tells you.
- **Reviewers abroad:** channels in other languages get English captions on the appeal video, an
  English summary on every doc and the description in both languages; every kit drops internal jargon.
- The appeal now opens with **why the channel exists and who it is for**, in your own words.
- "How to avoid it next time" adds one free habit: keep the record of each human step as you work, so
  the next review finds it ready.

**v1.1.1 (2026-11-20)**

- "How to avoid this next time" now asks how strict you want to be: **Light** (keep revenue first,
  only changes that cost no views), **Balanced** (small tests) or **Strict** (best odds at re-review,
  including the costly changes). The appeal stays the main job; nothing is presented as a required cut.

**v1.1.0 (2026-11-20)**

- New rejection type: **unsatisfying or off-putting content**, the branch of "inauthentic content"
  YouTube spelled out in July 2026, with its own appeal route (earned story arcs, the value on screen,
  how pictures, words and faces are kept consistent).
- The channel audit now counts bait titles, checks upload cadence and how fixed your runtimes are,
  samples random moments of your newest videos for pictures that do not match the narration, and
  checks for an AI presenter giving advice on sensitive topics.
- Every appeal now ends with **how to avoid this rejection next time**: your channel's triggers,
  forward production rules, and the decisions that stay yours (with their trade-offs).
- Generic / repetitive appeals add a "not a factory" layer: runtimes that follow the story and the
  decisions a person made.
- The causes behind unsatisfying / off-putting rejections come from Pedro
  ([@howtopedro](https://x.com/howtopedro)).

Have more insights, or want to take part in this project? Please reach out on X
([@enricpedro](https://x.com/enricpedro)) or open an issue.

### Appeal Maker: what you need

| Need | Why | How |
|---|---|---|
| **Claude Code** (paid Claude plan) | runs the skill on your computer, where your files are | [claude.com/claude-code](https://claude.com/claude-code) |
| **Python 3** | runs the two helper scripts (no extra packages) | Mac: run `xcode-select --install` if `python3` is missing · Windows: [python.org](https://www.python.org/downloads/) |
| **ffmpeg** | finds the cuts in your video, pulls frames, makes the MP3 | Mac: `brew install ffmpeg` · Windows: `winget install Gyan.FFmpeg` |
| **Google Drive connector** (recommended) | Claude creates the docs folder for you | claude.ai > Settings > Connectors > Google Drive. Without it, Claude writes HTML files and you upload them to Drive. An uploaded .html becomes a Google Doc only when Drive's "Convert uploads" setting is on (Drive > Settings); otherwise right-click the file > Open with > Google Docs |
| **yt-dlp** | reads your channel's public video list (titles, views) and your videos' captions from YouTube, no account or API key needed | Mac: `brew install yt-dlp` · any system with Python: `pipx install yt-dlp` (plain `pip install yt-dlp` fails with "externally managed environment" on recent Python) · Windows: `winget install yt-dlp.yt-dlp`. If you already have a YouTube data connector in Claude, that works too |
| Whisper (only if you have no subtitles) | makes subtitles from your video | `pip install openai-whisper` |
| Pillow (optional) | trims transparent card images | `pip install pillow` |
| Premiere Pro + `premiere-pro` MCP (optional) | Claude builds the layers demo timeline for you | any editor works: you can also screen-record your own project |

**Your own files.** The minimum is **one finished episode video and its script**. Everything else
makes the appeal stronger: scene images and their prompts, voiceover, subtitles (.srt), edit project
or AI-tool project, card templates, any notes on how you make the channel. Claude asks what you have
and builds the appeal from that.

**No final video file?** Common on long videos: the export was deleted to save space and the Studio
download keeps failing. You can still build the full kit:

- YouTube's own captions of the published video (Claude fetches them with yt-dlp) stand in for the
  subtitles, and for the script if you have no copy.
- A screen recording of your editor's timeline playing (about 20 seconds) is the layers demo.
- The voiceover is exported from your edit with the music muted.
- Frames come straight from the published video.

The timeline recording and the voiceover export are your homework: Claude tells you so at the start,
so you can make them while it builds the docs.

### Appeal Maker: install

#### Option A: as a plugin (recommended, you get every update)

After adding the marketplace (see the top of this page), run in a Claude Code session:

```
/plugin install appeal-maker@factum-skills
```

Then restart Claude Code (or run `/reload-plugins`). The skill appears as `/appeal-maker:appeal-maker`.

#### Option B: copy the skill folder (no updates)

1. Download this repository (green **Code** button > **Download ZIP**) and unzip it.
2. Copy the folder `plugins/appeal-maker/skills/appeal-maker` into your Claude skills folder, so you
   end up with exactly:
   - Mac / Linux: `~/.claude/skills/appeal-maker/SKILL.md`
   - Windows: `C:\Users\<you>\.claude\skills\appeal-maker\SKILL.md`

   Mac, in Terminal, from the unzipped folder:
   ```
   mkdir -p ~/.claude/skills && cp -R plugins/appeal-maker/skills/appeal-maker ~/.claude/skills/
   ```
3. Restart Claude Code. Type `/` and you should see `appeal-maker` in the list.

### Appeal Maker: get your files ready

Claude Code reads files straight from your computer. **You do not link or connect any folders**; you
only need the files on disk and Claude pointed at them.

1. **Make one folder for the appeal** and put the walkthrough episode's files in it (the most recent
   episode you still have the most files for). For example:
   ```
   My Channel Appeal/
     final.mp4              the finished episode
     script.txt             its script (any text file)
     subtitles.srt          if your editor or tool can export them (optional)
     images/                the scene images or footage (optional)
     prompts.txt            the image prompts you used (optional)
     voiceover.mp3          the clean narration, no music (optional)
     project/               your edit project, or screenshots of your tool or editor's timeline (optional)
     notes.txt              anything on how you make the channel: style rules, checklists (optional)
   ```
   Only `final.mp4` and the script are required (no video file anymore? see "No final video file?"
   above). Every extra file makes the appeal stronger.
2. **Start Claude Code inside that folder** (in Terminal: `cd "My Channel Appeal"` then `claude`).
   Files elsewhere: give Claude the path when it asks, or run `/add-dir <folder>` once.
3. **Cloud folders** (Dropbox, Google Drive, iCloud): make the files **available offline** first.
   "Online only" files look empty to Claude.
4. **Have the Studio rejection screen open**: Claude will ask for the exact reason, which options it
   shows (appeal or edit and reapply) and the deadline.

Your titles and thumbnails need nothing from you: they are public, so Claude reads them from YouTube
with `yt-dlp` (or a YouTube data connector, or a list you paste). If YouTube answers "Sign in to confirm
you're not a bot", update yt-dlp (`brew upgrade yt-dlp` or `pipx upgrade yt-dlp`) or paste the list.
Nothing is remembered between sessions; if you start a new one, Claude asks again.

### Appeal Maker: use it

1. Open Claude Code in your appeal folder (see "get your files ready" above).
2. Type `/appeal-maker:appeal-maker` (plugin install) or `/appeal-maker` (manual install), or just say
   something like:
   *"My channel was rejected for reused content, make me an appeal."* Plain words trigger it too:
   *"My channel got demonetized for ..., can you help me appeal?"*
3. Answer its questions: channel URL, the exact rejection reason, **which options the Studio
   rejection screen shows and the deadline**, whether you run other monetized channels, how you make
   an episode, and where your files are.
4. Claude then works through the steps:
   1. **Explains the route**: what the appeal and the reapply each mean for you, the odds for your
      rejection reason, and what not to do (never delete videos before an appeal, hold YPP
      applications on your other channels).
   2. **Audits your channel** the way a reviewer sees it (name, About, title patterns, bait titles,
      thumbnails, upload cadence and runtimes, near-identical episodes, random moments where the
      picture may not match the narration, AI presenters on sensitive topics, AI disclosure) and lists
      the risks. For a generic / repetitive or unsatisfying / off-putting rejection it also drafts a
      **Titles and Thumbnails sheet**: a new title and a thumbnail brief per video, newest and most
      viewed first. You decide what to apply, by hand in Studio.
   3. **Picks the episodes**: two very different published ones (reused), 8 to 10 (generic /
      repetitive) or 3 to 4 with real story arcs (unsatisfying / off-putting), and one recent episode
      to walk through.
   4. **Builds the docs** in Google Drive.
   5. **Builds the annotated script** of the walkthrough episode, straight from your final video.
   6. **Prepares the media** to show on screen, including the layers demo.
   7. **Writes the appeal video script** and the upload title and description, then checks the kit
      against the whole method before handing it over.
   8. **Tells you how to avoid it next time**: what triggered the rejection on your channel and the
      production rules that prevent it.
   Expect several long turns, not one quick answer: in testing, a full kit took about 4 heavy turns
   (questions, audit, then the docs and the script).
5. **Do the "Before you record" checklist** at the top of the appeal script doc. Then record:
   face cam for the open and close, screen recording for the middle, following the [SCREEN] cues.
6. Upload the video as **Unlisted** on the same channel (keep it there) and submit its link in the
   YouTube Studio appeal form. Nothing about the appeal goes in its description.

### Appeal Maker: tips

- **Read the checklist first.** A channel name or About that does not match the videos, one title
  formula on every video, or missing AI disclosure can sink an appeal no matter how good the video
  is. Claude flags them; what you change is your call (and never delete videos before an appeal).
- **Protect your other channels.** While one channel is suspended, do not apply or reapply any other
  channel to YPP, do not move AdSense, and do not repost the suspended channel's content elsewhere.
- **Be truthful.** If a TTS voice narrates, say "a licensed narration voice". If images are AI-made,
  say "made for this episode from our own written description of each scene". The appeals that won
  said exactly that.
- **Look at everything you show.** Claude audits the walkthrough episode's frames, but check them
  yourself too: one wrong image or a wrong fact card on screen undercuts the whole appeal.
- If shot detection splits or merges shots on your video, ask Claude to rerun it with a different
  threshold.

---

## Reviewer View

<p align="center"><img src="assets/reviewer-view-banner.png" alt="Reviewer View, a Claude Code skill by Factum Club" width="100%"></p>

**A Claude Code skill that shows your YouTube channel the way Google's patent describes the human
reviewer's screen.** Made by Enric ([@enricpedro](https://x.com/enricpedro)) and shared free by
**[Factum Club](https://factumclub.com)**.

Google patent **US 12432420 B2** ("Content Sharing Platform Channel Review Using A Virtual Assistant",
filed 16 January 2024, granted 30 September 2025) describes a screen for the person who reviews a
channel: panels for the channel, the policy under review and the account, the channel's videos, and a
virtual assistant, a language model, that answers the reviewer's questions from the channel's metadata
and video transcripts. This skill makes Claude rebuild that screen for **your** channel from public
data, so you see what a reviewer would see before YouTube does:

- **one HTML file** laid out like the patent's FIG. 3: the reviewer actions bar on top, the channel,
  policy, account and description panels on the left, the virtual assistant in the centre, the data
  source selector and review history on the right. Below it, marked as additions from this skill and
  not from the patent, your **newest 20 and 10 most viewed videos** (the last five outlined)
- the assistant answers the **seven preset questions** the patent lists ("What is this channel
  about?", "What are the titles of the last five videos...", "What is the viewer interaction score...",
  and so on), short and factual, each saying which videos or transcripts it rests on
- the patent's **"Include external information"** checkbox, off by default as in the patent; if you turn
  it on, Claude searches outside YouTube and reports whether the channel's identity and topic match
- an account panel that holds only what **you** tell it, because only the owner knows it
- a short list of **what a reviewer would notice**, with the evidence for each line
- then Claude **keeps answering reviewer questions** in the chat, from the same data

**The rule of this skill: show only what the patent describes.** It invents **no score, no
probability and no verdict**, because the patent describes none. The viewer interaction score has no
public definition, so the page shows likes and comments per 1,000 views, labelled as proxies and
nothing more. The skill never says whether a channel "passes" or "will be demonetized".

**What to expect, honestly.** A patent shows what was filed, not what YouTube runs: nothing here says
YouTube uses this screen, how often, or on which channels. The page follows the layout of FIG. 3
but is drawn from scratch, not copied from the figure, and it is not a YouTube screen. The sample (20 newest, 10 most viewed) is this
skill's setting, based on YouTube saying reviewers look at recent and most viewed videos; it is not in
the patent. Violation counts, policy scores, the contact email, whether YouTube shows ads on a video
and the made-for-kids setting cannot be seen from outside, and the page says so. Transcripts are the
uploaded captions or YouTube's automatic ones, so they can contain errors. Where the patent and the
public data run out, the skill says so instead of filling the gap.

Use it on your own channel, or on one whose owner agrees. It reads public pages with `yt-dlp`, never
logs in, and the page stays a local file on your computer. Notes on which part of the screen comes from
which paragraph of the patent:
[`patent-map.md`](plugins/reviewer-view/skills/reviewer-view/references/patent-map.md).

### Reviewer View: what you need

| Need | Why | How |
|---|---|---|
| **Claude Code** (paid Claude plan) | runs the skill on your computer | [claude.com/claude-code](https://claude.com/claude-code) |
| **Python 3.9 or newer** | runs the two helper scripts (no extra packages) | Mac: run `xcode-select --install` if `python3` is missing, Windows: [python.org](https://www.python.org/downloads/) |
| **yt-dlp** (a recent one) | reads the channel, the video list and the captions, no account or API key needed | Mac: `brew install yt-dlp`, Windows: `winget install yt-dlp.yt-dlp`, or `pip install -U yt-dlp`. If a fetch fails, update it first |

### Reviewer View: install

#### Option A: as a plugin (recommended, you get every update)

After adding the marketplace (see the top of this page):

```
/plugin install reviewer-view@factum-skills
```
Then restart Claude Code (or run `/reload-plugins`). The skill appears as
`/reviewer-view:reviewer-view`.

#### Option B: copy the skill folder (no updates)

1. Download this repository (green **Code** button > **Download ZIP**) and unzip it.
2. Copy the folder `plugins/reviewer-view/skills/reviewer-view` into your Claude skills folder, so you
   end up with exactly:
   - Mac / Linux: `~/.claude/skills/reviewer-view/SKILL.md`
   - Windows: `C:\Users\<you>\.claude\skills\reviewer-view\SKILL.md`

   Mac, in Terminal, from the unzipped folder:
   ```
   mkdir -p ~/.claude/skills && cp -R plugins/reviewer-view/skills/reviewer-view ~/.claude/skills/
   ```
3. Restart Claude Code. Type `/` and you should see `reviewer-view` in the list.

### Reviewer View: use it

Open Claude Code in any folder (the page and work files go in a `reviewer-view/` folder under it),
type `/reviewer-view:reviewer-view` (plugin install) or `/reviewer-view` (manual install), or just say
something like:

- *"Show me what a reviewer would see on https://www.youtube.com/@mychannel. I am worried about the
  generic / repetitive content policy."*
- *"Reviewer view for my channel, with external information on."*

Claude asks for the channel, the policy you are worried about, whether to look outside YouTube, and
(all optional) what only you know: other channels on the same Google account, past strikes or notices,
the account's country. It fetches the data, reads every title, description and transcript, answers the
seven questions, builds the page and opens it. Ask it more reviewer questions in the chat afterwards.

---

## AdsPower Check

<p align="center"><img src="assets/adspower-check-banner.png" alt="AdsPower Check, a Claude Code skill by Factum Club" width="100%"></p>

**A Claude Code skill that checks an AdsPower browser profile before you open it.** Made by Enric
([@enricpedro](https://x.com/enricpedro)) and shared free by **[Factum Club](https://factumclub.com)**.

You run each channel (or each client account) in its own [AdsPower](https://www.adspower.com/share/factum) profile behind its own proxy, so
the accounts stay separate. That only works if every profile looks like one ordinary computer or
phone. Paste the profile's fingerprint settings and Claude:

- names the **device the profile is meant to be** (for example "Windows desktop, Chrome, NVIDIA card,
  8 cores") and checks every field against it
- finds **leaks**: fields left on `Real` that carry whichever computer opens the profile, and a
  WebRTC setting that shows your real IP
- finds **contradictions**: a Mac user agent with a Windows graphics card, more RAM than Chrome can
  report, a 2015 graphics card next to this month's browser, a timezone that does not match the proxy
- gives **the exact value to paste** for every fix, from a set of consistent Windows, Mac and iPhone
  presets, grouped as fix first / contradictions / worth changing
- knows what **not to touch** on a profile that is already signed in (no "New fingerprint", no
  browser switch), so a fix never turns into a sudden device change
- optionally keeps a **local register** of your profiles' canvas noise, MAC and device name and warns
  when two profiles share one

**Your accounts stay yours.** Claude never repeats, saves or looks up your proxy, IP, password, login
or profile name, never puts them in a web search, and writes nothing to disk unless you say yes to the
local register (which stores no proxy, IP or account names). The best paste is the **Fingerprint**
section alone.

**What to expect.** The fingerprint is one part of keeping accounts apart. A flagged proxy IP, one
login signed in across several profiles, or the same behaviour on every account can link them anyway;
the skill tells you when one of those applies. It does not help with phone verification, security
checks, or bringing back an account a platform terminated.

### AdsPower Check: what you need

| Need | Why | How |
|---|---|---|
| **Claude Code** (paid Claude plan) | runs the skill | [claude.com/claude-code](https://claude.com/claude-code) |
| **[AdsPower](https://www.adspower.com/share/factum)** | the profiles being checked | download it from [adspower.com/share/factum](https://www.adspower.com/share/factum); the paste comes from the profile's **Edit** page or the overview panel |

Nothing else: no scripts, no API key, no connection to AdsPower.

### AdsPower Check: install

#### Option A: as a plugin (recommended, you get every update)

After adding the marketplace (see the top of this page):

```
/plugin install adspower-check@factum-skills
```
Then restart Claude Code (or run `/reload-plugins`). The skill appears as
`/adspower-check:adspower-check`.

#### Option B: copy the skill folder (no updates)

1. Download this repository (green **Code** button > **Download ZIP**) and unzip it.
2. Copy the folder `plugins/adspower-check/skills/adspower-check` into your Claude skills folder, so
   you end up with exactly:
   - Mac / Linux: `~/.claude/skills/adspower-check/SKILL.md`
   - Windows: `C:\Users\<you>\.claude\skills\adspower-check\SKILL.md`

   Mac, in Terminal, from the unzipped folder:
   ```
   mkdir -p ~/.claude/skills && cp -R plugins/adspower-check/skills/adspower-check ~/.claude/skills/
   ```
3. Restart Claude Code. Type `/` and you should see `adspower-check` in the list.

### AdsPower Check: use it

1. In AdsPower, open the profile's **Edit** page and copy the **Fingerprint** section (select the
   text, or take a screenshot). Leave the proxy and account sections out: they are not needed.
2. In Claude Code, type `/adspower-check:adspower-check` (plugin install) or `/adspower-check` (manual
   install) and paste it, or just paste it and say *"check this AdsPower profile"*.
3. Answer the short questions: the proxy's country, the browser (SunBrowser = Chrome, FlowerBrowser =
   Firefox) if it is not in the paste, which computer will open it (Windows or Mac), and whether the profile is already signed in to an account.
4. You get one line per change, `Field: current -> new value`. Apply them in AdsPower, then paste the
   Fingerprint section again: some AdsPower switches reset other fields, and the second check catches it.

Checking several profiles? Paste them one after another in the same session, or say yes to the local
register, and Claude flags any canvas noise, MAC address or device name two profiles share.

### AdsPower Check: tips

- **Check before the first sign-in.** On a new profile everything can still change. On a signed-in
  profile, only real leaks are worth a device change.
- **Open a Mac profile on a Mac and a Windows profile on Windows.** A Windows profile opened on a Mac
  shows the Mac's fonts unless the Fonts setting is changed. The skill gives you the list and a short test
  to run before the first sign-in.
- **Press "New fingerprint" once at most**, on a new profile only. Each press redraws values you may
  already have fixed.
- **One proxy IP per account, never reused.** Check the IP before the first sign-in: a
  datacenter-flagged IP undoes a clean fingerprint. [Factum Proxy Check](https://www.factumclub.com/en/tools/proxy-check)
  does it in the browser, free, once a day: YouTube's bot wall, Google sign-in, Reddit, reputation,
  blocklists and header leaks, with one verdict.
- **Never sign one shared login into several profiles.** That links them no matter how clean each
  fingerprint is.

---

## Make it yours

These skills are open. **Reuse them, repurpose them, adapt them or build on them as you see fit, for your own
channels or for clients, as long as you credit both Enric ([@enricpedro](https://x.com/enricpedro))
and Factum Club ([factumclub.com](https://factumclub.com))** wherever you share or publish what you
made from them.

- **Just use them:** install a skill as a plugin (Option A) and you get every update.
- **Adapt one to your channel:** copy the skill into `~/.claude/skills/<skill-name>` (Option B) and edit
  its `SKILL.md`: your tools, your production steps, your rules. Claude follows whatever you write there.
- **Improve it for everyone:** fork this repository, make your change, and open a pull request. Good
  fixes get merged and reach everyone who installed the plugin.
- **Report an outcome:** won or lost an appeal with Appeal Maker? Open an issue with the **Appeal outcome**
  form. Real outcomes are the most useful contribution: they keep the track record and the odds
  honest.

Three things before you fork or send a pull request:

1. **Keep your own channel details out of it.** This repository is public, so anything you send back is
   public too. Channel names, handles, links and numbers belong in your local copy only.
2. **Rename the marketplace in your fork.** Change `"name"` in `.claude-plugin/marketplace.json` to
   something other than `factum-skills`, or Claude Code will not let you add both yours and this one.
3. **Keep the credit line** in `README.md`, each `SKILL.md` and the scripts.

---

## Factum Club

<p><b>My YouTube network, run in the open.</b><br><i>What's done, not what's promised.</i></p>

These skills come out of a real operation: a network of YouTube channels run with AI, where
monetization appeals were won and lost and every lesson went into the methods above. **Factum Club** is
the paid community where that operation is shared as it happens. It is an operator's logbook, not an
academy.

What members get:

- **A weekly report:** the numbers, the decisions and why, one teardown, one piece of the production
  pipeline under the hood, the tests running, the graveyard (what failed and why) and next week's bets.
- **The archive:** niche research, the script method, the production stack with its cost sheet,
  launching a channel, monetization appeals (the full walkthrough behind Appeal Maker) and turning scripts
  into an ebook.
- **The members' Discord**, in English and in Spanish (*también en español*).
- **A founding price for early members**, kept for as long as you stay. The price goes up as the
  archive grows.

Public posts show the results. Members get how it was done.

**[factumclub.com](https://factumclub.com)**

---

## What is in this repository

| Path | What it is |
|---|---|
| `.claude-plugin/marketplace.json` | the plugin catalog Claude Code reads when you add this repository |
| `plugins/appeal-maker/skills/appeal-maker/SKILL.md` | the method Claude follows |
| `plugins/appeal-maker/skills/appeal-maker/scripts/shotlist-from-video.py` | finds the cuts in a finished video, saves one frame per shot, contact sheets |
| `plugins/appeal-maker/skills/appeal-maker/scripts/annotate-script.py` | writes every image and card into the script at the exact line it appears |
| `plugins/reviewer-view/skills/reviewer-view/SKILL.md` | the method Claude follows to build the reviewer screen |
| `plugins/reviewer-view/skills/reviewer-view/scripts/fetch_channel.py` | reads the public channel, the newest and most viewed videos and the captions (yt-dlp) |
| `plugins/reviewer-view/skills/reviewer-view/scripts/build_view.py` | measures the data and builds the one-file HTML reviewer screen |
| `plugins/reviewer-view/skills/reviewer-view/references/patent-map.md` | which part of the screen comes from which paragraph of the patent, and what is not in it |
| `plugins/adspower-check/skills/adspower-check/SKILL.md` | the AdsPower profile check Claude follows |
| `plugins/adspower-check/skills/adspower-check/references/device-presets.md` | consistent Windows, Mac and iPhone values the fixes come from |
| `plugins/adspower-check/skills/adspower-check/references/font-check.md` | which Fonts setting to use, the Windows font list and the live font test |
| `.github/ISSUE_TEMPLATE/` | the forms for reporting an appeal outcome or a problem |

## License

MIT. Use it, change it, share it, repurpose it, commercially or not, as long as the credit stays:
**Enric ([@enricpedro](https://x.com/enricpedro)) and Factum Club ([factumclub.com](https://factumclub.com))**.
See [LICENSE](LICENSE).

---
