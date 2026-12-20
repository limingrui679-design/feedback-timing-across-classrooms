# Data and attribution

Emily R. Fyfe and the ManyClasses 1 research team carried out the feedback-timing experiment in fall 2019 and released the data. The 38 courses used Canvas and spanned 15 campuses in five university systems. For each student, feedback became available immediately after submission on some quizzes and one to five days after the due date on others, depending on the instructor’s chosen delay. Canvas displayed immediate feedback at submission. To see delayed feedback, students had to choose to return after its release. To enter the released analysis, an enrollment required consent, completion of at least one assignment under each timing condition, and at least one posttest assessment under each condition. The authors standardized relevant posttest scores within assessment and computed each student's mean standardized score for immediate-feedback material minus the corresponding mean for delayed feedback. Thus a positive `outcome` favors immediate feedback. The unit is a difference in standardized posttest scores. [Original article, “Condition differences on performance”](https://doi.org/10.1177/25152459211027575) · [Authors’ project and materials](https://osf.io/q84t7/)

We joined two version-1 files from the project's **Data** folder. The student file supplies anonymous site, course and student codes and the already computed `outcome`. The course file supplies the same course and site codes and `Quiz_TypeOfFeedbackContent`. [Student outcomes and moderators](https://osf.io/g7q4w/) · [Class moderators](https://osf.io/tjkyr/) · [File names, download URLs and SHA-256 checksums](source.json)

## Course aggregates

Each row in [classes.csv](classes.csv) represents one course. The rows are sorted by numeric site and course code.

| Column | Meaning |
| --- | --- |
| `site`, `course` | Anonymous integer site and course codes as released. Each course maps to one site. A site corresponds to a campus. |
| `format` | Quiz feedback **content**. The original categories are `Correct answer` (17 courses), `Explanation` (16) and `Verification` (5). |
| `n`, `total` | Number of participating enrollments in the course and the sum of their signed outcome contrasts. Divide `total` by `n` for the observed course mean. |
| `n_unique`, `total_unique` | Corresponding count and sum restricted to students appearing in exactly one course across the release. Divide `total_unique` by `n_unique` for the sensitivity-analysis mean. |

The 2,081 enrollments correspond to 2,068 distinct student codes across 38 courses at 15 campuses. Thirteen students appear in two courses each, always at the same campus. Removing both enrollments for every such student leaves 2,055 records. Counts change in ten courses across five campuses, and all 38 courses remain in the sensitivity analysis. The preparation code rejects repeated entries for one student in the same course, any student appearing at multiple campuses, and any course with missing observations in either population. Decimal sums preserve the precision of the source text.

## Reconstruct and verify

The default command checks the published aggregate against its checksum offline. The online command downloads the two original CSVs into memory, recovers interrupted downloads through the versioned OSF storage address, verifies the file sizes, both hashes and the sample accounting, rebuilds the aggregates, and compares their bytes with the version in this repository.

```sh
python -m study.prepare
python -m study.prepare --fetch
```

An existing download can be verified offline by saving the source files outside this repository as `students.csv` and `classes.csv` and running `python -m study.prepare --raw-dir /path/to/source-files`. Add `--output /path/to/rebuilt-classes.csv` to either reconstruction command to save the verified aggregate. The distributed table contains counts, sums and course metadata. The repository's MIT license covers the analysis software. Credit the ManyClasses research team and its published release when reusing the source data.

## Reported class sizes

The [38 course sizes](sizes.csv) use the original class moderator file from Fyfe and colleagues, [OSF version 1](https://osf.io/tjkyr/). The value of `Class_Size` describes the class and can exceed the number with a measured outcome. The course and campus IDs match the two keys in `classes.csv`. To verify against the archived file use `python -m study.rosters`, or `python -m study.rosters --local /path/to/classes.csv` with the original OSF metadata. Pass `--write` to reconstruct the table.
