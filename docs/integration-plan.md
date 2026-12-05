# File Workflow Integration Plan

Started: 2026-12-03

## Purpose

Connect the TypeScript directory scanner, Python analyzer, and Python networking programs into a workflow for organizing and copying camera photos and videos. This document records design decisions and next steps; it does not claim that integration is implemented.

Van will make the design decisions and write most of the code. Coaching will focus on explanations, small implementation steps, and reviews of his attempts.

## Agreed workflow

Scan -> plan and preview -> confirm dates and groups -> copy -> compare expected and actual results.

The user selects a source folder, a destination folder/computer, and an action. Settings should eventually include whether to separate photos and videos and the size threshold for large videos. A GUI is desired; whether to begin with a console interface remains open.

### Module responsibilities

* Scanner: gather information about every file, including paths, extension, size, and available dates, and write the inventory CSV.
* Analyzer: read the inventory, classify files, apply organization settings, build date groups, and plan where every file should go.
* Networking: copy files according to the plan and collect outcomes. Single-file copying, hash verification, duplicate skipping, and conflict renaming already exist; manifest-driven batch transfer remains to be built.
* Final report: compare expected files and destinations against actual results, showing saved, skipped, failed, and missing outcomes. Account for numbered filenames chosen by the receiver.

Keep the original relative folder structure under each named group:

`destination / group-name / original-relative-path`

Preserving this structure in network transfers still needs implementation; collecting relative paths alone does not implement it.

Files are copied. Deleting originals is outside the current scope.

## Date decisions

* Prefer capture metadata from the camera file.
* If capture metadata is missing and a filesystem modification date is available, ask the user whether to use it or enter a date.
* Store an approved or user-entered date in the inventory only. Do not change the source file's embedded metadata.
* Keep the effective date and its source distinguishable from the original metadata. Suggested sources: camera metadata, approved modification date, user entered.
* Writing dates into file metadata is deferred to a later feature.

Metadata extraction libraries, exact CSV fields, time-zone handling, date input format, and behavior when no date is supplied remain to be decided after inspecting the existing code. Preserve available original date information rather than silently inventing a time or time zone.

## Grouping decisions

1. Sort photos and videos by effective capture date/time.
2. Automatically connect consecutive files whose gap is at most 24 hours. This is a rolling gap, not a calendar-day boundary.
3. When the boundary gap between neighboring groups is over 24 hours and at most 48 hours, show a representative photo from each group and ask whether they belong together.
4. Approved merges connect the groups into a larger group. A group may span many days through consecutive connections.
5. Ask the user to name each final group. Use the term group rather than trip; the chosen name becomes its destination folder name.

Preview behavior for video-only groups, files without an approved date, name conflicts, and invalid folder names still needs design.

## Planning outputs

Desired outputs include photo, video, large-video, and miscellaneous-file CSVs, plus confirmation information for the final comparison.

Proposal awaiting a final schema decision: use one master transfer manifest with one row per source file, then generate category CSVs as views of it. This avoids copying a large video twice because it appears in both a video report and a large-video report.

The final plan must record enough information to connect each source file, planned destination, and actual transfer result. Exact columns and whether category lists overlap for reporting remain open.

## Implementation milestones

- [x] Save the current working module versions as a Git checkpoint before integration.
- [x] Inspect scanner CSV fields and analyzer inputs/outputs. Identify what can be reused.
- [ ] Agree on inventory and transfer-manifest schemas, including date provenance and relative paths.
- [ ] Add missing scanner fields and verify them on a small folder.
- [ ] Add capture-metadata extraction and the date approval/input flow. Decide which component owns extraction before coding it.
- [ ] Implement and test automatic 24-hour grouping independently of a GUI.
- [ ] Add group previews, optional 48-hour merges, and group naming.
- [ ] Generate planned destinations and category manifests; check that every source file is accounted for.
- [ ] Connect the workflow through a small launcher/interface.
- [ ] Add manifest-driven transfers and preserve relative subfolders on the receiver.
- [ ] Reconcile transfer receipts with the plan and report outcomes.
- [ ] Test a complete small-folder workflow before trying a full camera card.

## Immediate next session

Read the scanner, a sample inventory CSV, and the analyzer together. Map existing fields to the required workflow, then choose the smallest inventory change for Van to implement. Resolve design choices as they become relevant; do not build the whole workflow at once.

## Inventory review — 2026-12-03

Reviewed scanner source, CSV writer, scanner entry point, analyzer source, and the analyzer's sample inventory. This was a source inspection, not a fresh execution test.

* Scanner output columns: `relative_path`, `name`, `extension`, `size_bytes`, `modified_at`. Paths use forward slashes. Modification time is already collected from `stat().mtime` and exported as an ISO string. Capture metadata is not collected.
* The analyzer sample CSV has only `relative_path`, `extension`, and `size_bytes`. The analyzer currently uses these three fields; scanner output already includes them, and its extra fields can remain in the loaded dataframe.
* Reusable scanner pieces: recursive traversal, file stats, relative paths, CSV escaping/writing, and tree/summary display. Its entry point still runs hardcoded test folders rather than accepting a user-selected source/output.
* Reusable analyzer pieces: CSV loading, extension normalization, size summaries, photo/video filters, threshold comparison, and CSV export. Its current large-video threshold is strictly greater than 500,000,000 bytes; exactly that size is not classified as large.
* Analyzer outputs: `photos.csv`, `videos.csv`, `large_videos.csv`, `summary.csv`, and four PNG charts. Large videos also appear in `videos.csv`. Other file types contribute to summaries but have no dedicated miscellaneous-file CSV.
* Missing integration pieces: source-root context, capture/effective dates and provenance, date approvals, grouping, planned destinations, transfer manifests, and outcome reconciliation. A source root plus relative path can locate files; an absolute source path per row is an alternative to discuss.
* Analyzer currently generates charts before writing CSVs and also writes outputs to its default folder even when another folder is selected. Review empty-category handling and output ownership before using it as an unattended pipeline step.

Next design step: agree on the inventory schema before changing scanner fields. The modification date already exists, so do not add a duplicate date column to solve that requirement. Decide how source-root context is supplied and where capture-date extraction belongs.