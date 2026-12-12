# Body model

The 3D body model is generated and shared with AnatomyGuesser. After changing
`build/parts_table.py` or `build/build_model.py`, rebuild with `make model`
(which runs `build/build_model.py <bp3d_dir> <hra_dir> <za_obj_dir>
data/bodydata.js`).

## Sources

**BodyParts3D 4.0** (DBCLS): the `isa_` and `partof_` `*_element_parts.txt`
tables and both `*_BP3D_4.0_obj_99.zip` sets, unzipped into one directory.
~870 MB, not in the repo. `TARGETS` in `parts_table.py` lists the parts we
take. Some elements are filed under wrong concepts; `BAD_ELEMENTS` keeps them
out. Muscles are stored as separate heads/parts per side; `muscle()` merges
them into one target.

**Z-Anatomy** (CC BY-SA 4.0): structures BodyParts3D lacks, listed in
`ZANATOMY_TARGETS` in `parts_table.py`: external carotid and branches, fibular
artery, external jugular vein, five lung lobes, spinal cord, thyroid and
parathyroid glands, three pharynx regions, soft palate and uvula, parotid
glands, coccyx (male only), latissimus dorsi, abdominal wall muscles, jaw
muscles, main facial muscles. `ZANATOMY_CARVE` cuts BodyParts3D's sacrum where
Z-Anatomy's coccyx covers it. Z-Anatomy's internal carotid replaces ours (ours
has a hole at the bifurcation). `Startup.blend` is exported by
`make export-zanatomy` (keep `--disable-autoexec`). Meshes placed by
`build/zanatomy_transforms.json` from `make fit-zanatomy` (`build/fit_zanatomy.py`).
Rerun export and fit when `ZANATOMY_TARGETS` names new objects. Don't take
Z-Anatomy's non-commercial models (inner ear, kidney).

**HRA** (HuBMAP Human Reference Atlas, CC BY 4.0): the female pelvis (hip
bones, sacrum, coccyx), uterus, ovaries, fallopian tubes and breasts, listed in
`HRA_TARGETS`. GLBs from
`https://cdn.humanatlas.io/digital-objects/ref-organ/<name>/latest/`. Placed by
`build/hra_transforms.json` from `make fit-hra` (`build/fit_hra.py`). Rerun
only if source meshes change.

## Male and female bodies

Two bodies, switched by the Male/Female toggle (locked during quiz). The female
is the BodyParts3D male with the pelvis swapped for HRA's, plus female-only
organs. Parts only one body has carry `sex` in the model; the viewer loads the
shared parts plus the chosen body's. Female parts that replace a male one keep
its id (`hip_bone`, `sacrum`), so questions work in both. Questions whose answer
isn't in the chosen body are skipped.

## Female skin

An Anny body (NAVER LABS Europe, CC0 assets, Apache 2.0 code) fitted around the
female body by `make fit-anny` (`build/fit_anny.py`), saved as
`build/female_skin.npz`. The fit poses her onto our joints, adjusts body shape,
pushes the skin out wherever the male skeleton pokes through (except hands and
feet, which keep Anny's shape). Needs torch and anny (`make setup-anny`); don't
install `anny[smpl]` (non-commercial). Rerun when female anatomy changes.

## Groups

Organs made of several parts are `GROUPS` in `parts_table.py`, written into
`BODY_DATA.groups`: cerebrum, diencephalon, brainstem, heart, larynx, pharynx,
lungs, small intestine, large intestine. A group has no mesh of its own;
`meshesOf(id)` gives its parts' meshes, so a group id works as a question's
`answer`, `answers`, `also` or `show`, and picking any of its parts answers it.

Everything drawn but the skin is a target. Don't leave a visible remainder of
an organ as CONTEXT (the brain's white matter/ventricles, the lungs' vessel
trees, and small skull bones are parts). `SPLITS` cuts a part in two at a
bone's height: the sigmoid colon is BodyParts3D's descending colon below L5.

## Part names

Typed answers match the `part.<id>` name or any `alias.<id>` in `i18n/en.js`
(pipe-separated). Give new parts aliases for common lay or alternate names.
"Left" and "right" count only against names that have one: "left femur" is the
femur, but "left atrium" and "right atrium" are different parts.

## Licensing

BodyParts3D is CC BY-SA 2.1 JP, Z-Anatomy CC BY-SA 4.0, HRA CC BY 4.0. The
combined model (`data/bodydata.js`) is released under CC BY-SA 4.0 (which
BY-SA 2.1 allows for adaptations). Keep the attribution footer
(`viewer.attribution` and `ATTRIBUTION` in `build_model.py`).

## Known gaps

Neither source has a buccinator. Smaller facial muscles (zygomaticus minor,
risorius, depressors, levator labii, mentalis, nasalis, procerus, corrugator)
are in Z-Anatomy but not used. The female body uses male iliac arteries and
veins (HRA pelvis has no vessels). `fit_anny.py` builds without Z-Anatomy
parts, so the female skin wasn't pushed out over them. The larynx's small
muscles and colon's taeniae aren't drawn.
