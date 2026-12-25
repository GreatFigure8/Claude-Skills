# solution.json

One file drives both pages. `examples/sample.json` uses every feature once. **Bold** fields are required.

| Key | What it holds |
|---|---|
| **`meta`** | **`client`**, **`program`**, **`eyebrow`** (small line above the title), **`title`**, **`lede`** (2 to 3 sentences), **`cycle`** ("weekly billing cycle"; the button reads "Play the …"), **`footer`**. Optional: `finale` (line shown when the cycle ends), `functionsLabel`, `partnerAi`, `slug`, `stepMs` |
| `brand` | `primary` (dark, carries white text), `bright`, `accent` (light, reads on dark), `bg` (near-black), `font`. Also `ai`, `keep`, `oracle`, if one clashes with the accent. Six-digit hex |
| **`zones`** | Left to right, the lanes of the map |
| **`flows`** | Lines between systems |
| **`scenes`** | The storyboard, and the playable cycle |
| `gate` | The go-live gate: same shape as a scene, no `actor` needed |
| `option` | One either/or shown as a toggle above the map |
| `lenses` | Extra filter buttons: `[{id, name}]`. "All flows", "AI capabilities" and "Transition" appear by themselves |
| `figures` `pains` `functions` `ai` `decisions` | Sections under the map. Omit any you cannot fill honestly |
| `headings` | `steps`, `pains`, `functions`, `ai`, `decisions`: each `{title, lead}`. Required for each section present (`steps` always) |
| `assumptions` | Plain sentences, one per assumption |
| **`sources`** | Document or meeting names with dates |

`assume: true` can go on any node, flow, scene, pain, figure, function, ai item or decision. It shows an "Assumption" tag. List what was assumed in `assumptions`.

## Zones and nodes

`{name, kind, cols: [{label?, nodes: [...]}]}`. `kind`: `source`, `oci`, `fusion`, `down`. Usual order is source, OCI, Fusion, downstream. At most 6 columns in total and about 8 nodes a column.

Node: **`id`** (lowercase), **`name`** (up to 34 characters), **`sub`** (up to 44), **`status`** (`new`, `retained`, `retiring`, `option`), **`desc`**, `hub: true` (up to three systems the design turns on), `ai` (what AI does here; adds the badge), `solves: []` (short pain points), `decisions: ["KDD-01"]`.

The engine measures and spaces the boxes. You control only the column and the order. Put systems that talk to each other in neighbouring columns at similar heights, and stack direct hand-offs next to each other in one column.

## Flows

**`from`**, **`to`**, **`type`**, **`title`** (names what moves), **`desc`**, **`freq`** ("Daily", "On approval"), `two: true` (both ways), `how` (the mechanism: "OIC, REST"), `lens: []`, `decision`, `onlyA: true` (hidden when the option toggle is on B).

`type`: `core` (the process), `ai`, `keep` (existing link kept or re-pointed), `transition` (parallel run, temporary), `option` (appears only on B). One flow per pair of systems. Elsewhere a flow is written `"from>to"`, exactly as it was declared.

## Scenes

**`title`**, **`text`** (2 to 3 sentences), **`actor`**, **`flows`** (`["a>b"]`), `nodes` (extra systems to light), `when` ("Tuesday night"), `screen` (work area, page or job), `accounting: [{dr, cr, note}]`, `exception` (what breaks, and who catches it), `pains: [{text, src}]`, `meets: [{text, src}]`.

`src` is required on pains, meets and figures unless `assume: true`.

## The rest

- `figures`: `{value, text, src}`. Four at most.
- `pains`: `{title, text, src, design, nodes}`. `design` is how the solution answers it.
- `functions`: `{from, detail, to, nodes}`.
- `ai`: `{source, title, text, control, nodes}`. `source`: `fusion`, `oci`, `partner`.
- `decisions`: `{id: "KDD-01", question, by, options: [{name, note, lean?}], why, nodes}`. Exactly one `lean`.
- `option`: `{label, a, b, decision?, nodes?}`. A is the lean and shows first. Give the B-only nodes `status: "option"` and flows `type: "option"`.
