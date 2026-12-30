/* What each kind of page shows, when Astro draws its content too (src/views/). Python reads the documents, puts this
   together (`page.view = (kind, data)` in tools/) and hands it over; the drawing, and every word that isn't in a
   document, is in the view. A field ending in Html is text of the documents that Python has already made into HTML.
   A page whose kind is "html" is still drawn in Python. */

export interface Picture { src: string; alt: string; width?: number | null; height?: number | null }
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

export interface MoodGuideData { lede: string; today: string; statuses: { name: string; means: string }[] }

export interface NotFoundData {
  languages: string[];
  /** Pixel Deo shrugging, drawn by tools/pixel_deo.py. */
  pictureHtml: string;
}

/** One line for each kind of page. */
export type View =
  | { kind: "html"; data: string }
  | { kind: "episode"; data: EpisodeData }
  | { kind: "home"; data: HomeData }
  | { kind: "lore"; data: LoreData }
  | { kind: "mood-guide"; data: MoodGuideData }
  | { kind: "not-found"; data: NotFoundData }
  | { kind: "novel"; data: NovelData }
  | { kind: "paper"; data: PaperData }
  | { kind: "papers"; data: PapersData }
  | { kind: "search"; data: null }
  | { kind: "webcomic"; data: WebcomicData };
