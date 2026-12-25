# City views

Every city, kingdom and village as the games show it, and the layouts they are drawn from.

**Never edit this folder.** It is a copy of what [Vraki Atlas](https://github.com/Deovandski/vraki-atlas) makes. A change goes into Vraki Atlas, and [the City views workflow](../../.github/workflows/city-views.yml) brings it here in a pull request.

- `types.json`: the background types. `pixel` is the first and the default; others, such as an oil painting, can stand beside it.
- `<type>/<id>.png` or `.webp`: the picture of a place in that type.
- `<id>.json`: where its spots, ways out, streets and lamps are, the same for every type. The format is in Vraki Atlas's [views/README.md](https://github.com/Deovandski/vraki-atlas/blob/main/views/README.md).
- `sides/<id>.json` and `sides/<type>/<id>.png` or `.webp`: a second view of a place, such as the inside of Gandew's mountain, or a village's lighthouse from close by. The same data, and two more keys: `of` is the id of the place, and `side` is a word for what it shows (`inside`, `outside`, `lighthouse`, and others as Vraki Atlas draws them). A building that many towns share, such as the embassy, has `shared` instead of `of`, and one that belongs to no town, such as a cavern under the mountains, has `zone`, the id of its zone in [content/zones.json](../zones.json).
- `doors`, in any of these files, lead from one view to another and back. A project that doesn't know a view's `side` skips that view and the doors to it.
- `layouts/<id>.json`: the layout itself, for a project that draws its own towns. The format is in Vraki Atlas's [drafts/layouts/README.md](https://github.com/Deovandski/vraki-atlas/blob/main/drafts/layouts/README.md).

`<id>` is the place's id in [content/world-map.json](../world-map.json), where its name is too. A second view has an id of its own. `"status": "draft"` means Deovandski hasn't approved the layout yet.

The website publishes the folder at `/data/city-views/`, with a list of what is there in `index.json`, for projects that read the website, such as the Vraki West March campaign. [Sinoi the Fisherman](https://github.com/Deovandski/sinoi-the-fisherman) and [The Lenders of Vraki](https://github.com/Deovandski/The-Lenders-of-Vraki) read it from here.
