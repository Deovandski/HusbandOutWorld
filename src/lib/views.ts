/* What each kind of page shows, when Astro draws its content too (src/views/). Python reads the documents, puts this
   together (`page.view = (kind, data)` in tools/) and hands it over; the drawing, and every word that isn't in a
   document, is in the view. A field ending in Html is text of the documents that Python has already made into HTML.
   A page whose kind is "html" is still drawn in Python. */

export interface Picture { src: string; alt: string; width?: number | null; height?: number | null }
/** Where a page of the old blog comes from. */
export interface BlogPageSource { url: string; file: string; href: string }

export interface AboutData {
  title: string;
  /** A section without a heading is what comes before the first one. */
  sections: { id: string; heading: string; html: string }[];
  source: BlogPageSource;
}

export interface BlogData {
  textHtml: string;
  /** Oldest first, each named by its day. */
  photos: { full: string; thumb: string; alt: string; caption: string }[];
  /** Every tile is a square this wide. */
  size: number;
  source: BlogPageSource;
}

export interface GalleryData { folders: { id: string; name: string; pictures: { url: string; thumb: string; alt: string; name: string }[] }[] }

export interface EpisodeLink { url: string; n: number; title: string; vol: number; thumb: string }

export interface HomeData {
  banner: Picture;
  emblem: string;
  blurb: string;
  /** What is out so far: "the Prologue", "Chapter I"… Nothing when there is no episode yet. */
  webcomic: { parts: string[]; episodes: number } | null;
  playground: { title: string; blurb: string } | null;
  badgeMaker: { url: string; title: string; blurb: string };
}

export interface NovelData {
  ledeHtml: string;
  arc: { title: string; blurbHtml: string } | null;
  volumes: { id: string; url: string; title: string; chapters: number; size: string; blurbHtml: string; cover: Picture | null; storesHtml: string }[];
  /** Announced, not written yet: the status is the author's own line. */
  upcoming: { id: string; url: string; title: string; status: string; chapters: number; blurbHtml: string; cover: string }[];
  notes: { url: string; title: string }[];
}

export interface LoreData {
  picture: Picture | null;
  /** Whether there is an Interactive World Map to link to. */
  map: boolean;
  /** A to Z within each group, sorted in Python (the author's rule, see CLAUDE.md). */
  groups: { title: string; topics: { url: string; title: string; card: string; layer: "both" | "bts" }[] }[];
}

export interface WebcomicData {
  cover: Picture | null;
  tagline: string;
  episodes: EpisodeLink[];
  webtoon: string;
  supporters: string[];
  pages: { url: string; path: string };
  blogPage: string;
}

export interface EpisodeData {
  slug: string;
  n: number;
  title: string;
  short: string;
  /** Every picture of the strip is this wide. */
  width: number;
  pictures: { src: string; height: number }[];
  prev: string;
  next: EpisodeLink | null;
  webtoon: string;
  pages: string;
}

export interface PapersData {
  title: string;
  intro: string;
  credit: string;
  disclosure: string;
  terms: string[][];
  papers: {
    id: string; title: string; about: string; note: string; url: string; button: string;
    chapters: { n: number | null; url: string; title: string; desc: string; status: string }[];
  }[];
}

export interface PaperData {
  list: { url: string; title: string };
  paper: { url: string; title: string };
  /** The word "Chapter". */
  chapter: string;
  n: number | null;
  title: string;
  statusLabel: string;
  status: string;
  aboutHtml: string;
  bodyHtml: string;
}

export interface MoodGuideData {
  lede: string; today: string; statuses: { name: string; means: string }[];
  /** The graph of the days up to today: src/components/MoodHistory.astro. */
  history: { days: number; title: string; lede: string; label: string; table: string; heads: string[]; colors: string[]; names: string[] };
  /** The castle in the World Lore's own words: the public text, the notes, and who is inside. */
  castle: {
    title: string; html: string; btsHtml: string; abridged: string; url: string; more: string;
    insideTitle: string; inside: { name: string; url: string; html: string; more: string }[];
  };
}

export interface NotFoundData {
  languages: string[];
  /** Pixel Deo shrugging, drawn by tools/pixel_deo.py. */
  pictureHtml: string;
}

/** A step of a FlowChart (src/components/FlowChart.astro says what each kind looks like). */
export interface FlowStep {
  title: string; text?: string; icon?: string; code?: string;
  kind?: "step" | "start" | "end" | "decision" | "store" | "warn";
  branches?: { label: string; steps: FlowStep[] }[];
}
export interface FlowChartData { title?: string; across?: boolean; steps: FlowStep[]; caption?: string; words?: Record<string, string> }

/** content/tech-specs.json, with its stats counted. Text in "p", "doc", "sheet" and "intro" may hold HTML. */
export interface TechSpecsData {
  kicker: string; title: string; lede: string; intro: string;
  doc: string[][];
  stats: { n: number; label: string }[];
  specs: { id: string; title: string; body: SpecBlock[] }[];
}
export type SpecBlock = { chart: FlowChartData } | { p: string } | { code: string } | { why: string[][] } | { sheet: string[][] };

export interface DartsGame {
  players: Record<"you" | "rival", { name: string; darts: string; color: string; feather: string }>;
  dartsPerPlayer: number; roundSeconds: number;
  script: { who: string; text: string }[];
}

/** content/minari.json, each piece with its picture and address in the World Lore. */
export interface MinariGame {
  rules: { statuesPerPlayer: number; floraPerPlayer: number; lanes: number; roundsToWin: number; homeBonus: number; heightBonus: number };
  terrains: { id: string; color: string }[];
  regions: { name: string; lore: string }[];
  statues: { name: string; lore: string; img: string }[];
  flora: { name: string; lore: string; img: string }[];
  opponents: { name: string; id: string; level: string; lore: string; img: string }[];
}

export interface Quiz {
  bank: ({ answer: string; kind: string; img: string; alt: string; more: string } | { id: string; q: string; options: string[]; right: number; more: string })[];
  answers?: { key: string; name: string; kind: string; group?: string }[];
  facts?: { key: string; text: string }[];
  chatter?: string[];
  words?: Record<string, string>;
  save?: string; rounds?: number; choices?: number; trackSeen?: boolean; hello?: string;
}

export interface Strokes { grid: unknown; glyphs: unknown }
export type StrokeWords = Record<"pick" | "next" | "mode" | "trace" | "memory" | "canvasLabel" | "undo" | "clear" | "show" | "check" | "space", string>;

type BadgeFile = typeof import("../../content/badge-maker.json");
export interface BadgeMakerData {
  words: BadgeFile["words"];
  ranks: { id: string; label: string; wood: string; ink: string; balls: string[] }[];
  /** The badges from the books. One without an energy has none written. */
  presets: { id: string; name: string; place: string; guild: string; rank: string; energy?: number }[];
  start: string;
  art: string;
  version: string;
  places: string[];
  guilds: string[];
  lore: { url: string; text: string };
}

export interface BadgePageData { title: string; intro: string; badge: BadgeMakerData }

/** What is inside a FastTab of the Playground: a game, or a button to one on its own website. */
export type Game =
  | { kind: "badge-maker"; badge: BadgeMakerData; page: string }
  | { kind: "iso-darts"; game: DartsGame; save: string }
  | { kind: "link"; url: string; button: string }
  | { kind: "minari"; game: MinariGame; save: string }
  | { kind: "quiz"; quiz: Quiz }
  | { kind: "stroke-practice"; strokes: Strokes; practice: { label: string; items: string[] }[]; words: StrokeWords; save: string };

/** The games are A to Z, sorted in Python; `n` is a game's permanent number in the share code. */
export interface PlaygroundData { games: { id: string; n: number; title: string; introHtml: string; play: Game }[] }

/** The words of the SeasonMap, and the day it opens on. */
export type SeasonWords = Record<"day" | "snow" | "play" | "stop" | "look" | "spring" | "summer" | "fall" | "winter" | "turning" | "loading" | "failed", string> & { start: number };

/** A block of The Writers' Room: its kind (h, p, turn, quote) and its text. */
export type RoomBlock = string[];
export interface RoomPicture extends Picture { thumb: string }

/** content/writers-room.json, with its pictures looked up and the words of today counted. */
export interface WritersRoomData {
  title: string; gate: string; banner: string[]; intro: string;
  jump: Record<string, string>;
  switch: { label: string; short: string; raw: string };
  dream: { title: string; note: string; short: RoomBlock[]; raw_note: string; raw: RoomBlock[] };
  map: { title: string; intro: string; label: string; stages: { title: string; text: string; picture: RoomPicture }[] };
  seasons: {
    title: string; by: string; credit: string; intro: string[];
    map: SeasonWords & { spots: [string, number, number, number][] };
    months: [string, number][];
    year: number;
    picture: Picture;
    parts: { title: string; blocks: RoomBlock[]; pictures: { picture: RoomPicture; text: string }[]; links: string[][] }[];
  };
  versions: {
    title: string; intro: string; label: string; raw_note: string;
    list: { title: string; short: string[][]; raw: { from: string; lines: string[]; picture: RoomPicture | null } }[];
  };
  count: {
    title: string; intro: string; words_all: string; lines_all: string; words: string; lines: string; notes: string; novels: string;
    unit_label: string; units: string[]; chart_label: string; table: string; heads: string[]; table_note: string;
    /** A day, the notes' words and lines, then the novels'. The last one is today's. */
    rows: [string, number | null, number | null, number | null, number | null][];
    now: { notes: { words: number; lines: number }; novels: { words: number; lines: number } };
    marks: [string, number, number][]; key: string[]; finds: string[][];
    left: { title: string; rows: [string, number][]; note: string };
  };
  drafts: { title: string; intro: string; heads: string[]; list: { title: string; when: string; text: string[]; quote: string }[]; after: string; columns: RoomBlock[][] };
  mind: { title: string; columns: RoomBlock[][] };
  course: {
    title: string; intro: string; turn: string; lessons: { title: string; time: string; text: string; turn: string }[];
    sheet: { title: string; intro: string; lines: string[]; copy: string; copied: string; failed: string };
  };
  papers: { title: string; text: string; button: string };
}

/** One line for each kind of page. */
export type View =
  | { kind: "html"; data: string }
  | { kind: "about"; data: AboutData }
  | { kind: "badge-maker"; data: BadgePageData }
  | { kind: "blog"; data: BlogData }
  | { kind: "debug"; data: null }
  | { kind: "episode"; data: EpisodeData }
  | { kind: "gallery"; data: GalleryData }
  | { kind: "home"; data: HomeData }
  | { kind: "lore"; data: LoreData }
  | { kind: "mood-guide"; data: MoodGuideData }
  | { kind: "not-found"; data: NotFoundData }
  | { kind: "novel"; data: NovelData }
  | { kind: "paper"; data: PaperData }
  | { kind: "papers"; data: PapersData }
  | { kind: "playground"; data: PlaygroundData }
  | { kind: "search"; data: null }
  | { kind: "tech-specs"; data: TechSpecsData }
  | { kind: "webcomic"; data: WebcomicData }
  | { kind: "writers-room"; data: WritersRoomData };
