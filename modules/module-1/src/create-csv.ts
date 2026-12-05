// import { relative } from "node:path";
import { writeFile } from "node:fs/promises";
// The named fields accepted by the inventory CSV writer.
export interface InventoryRow {
    source_path: string;
    relative_path: string;
    name: string;
    extension: string;
    size_bytes: number;
    modified_at: string;
    captured_at: string | null;
}
// import { write } from "node:fs";

export async function writeCSV(outputPath: string, rows: readonly InventoryRow[]): Promise<void> {
    const header = createRow([
        "source_path", "relative_path", "name", "extension", "size_bytes", "modified_at", "captured_at"
    ]);
    // Keep column ordering here; the scanner works with named fields.
    const csvRows = rows.map((row) => createRow([
        row.source_path,
        row.relative_path,
        row.name,
        row.extension,
        row.size_bytes,
        row.modified_at,
        row.captured_at ?? ""
    ]));
    const csv = [header, ...csvRows].join("\n") + "\n";

    await writeFile(outputPath, csv, "utf8");
}

export function createRow(cells: readonly (string | number)[]): string {
    const row = cells
        .map((cell) => `"${String(cell).replaceAll('"', '""')}"`)
        .join(",");

    return row;
}



