// import { relative } from "node:path";
import { writeFile } from "node:fs/promises";
// import { write } from "node:fs";

export async function writeCSV(outputPath: string, rows: readonly string[]): Promise<void> {
    const header = createRow([
        "relative_path", "name", "extension", "size_bytes", "modified_at",
    ]);
    const csv = [header, ...rows].join("\n") + "\n";

    await writeFile(outputPath, csv, "utf8");
}

export function createRow(cells: readonly (string | number)[]): string {
    const row = cells
        .map((cell) => `"${String(cell).replaceAll('"', '""')}"`)
        .join(",");

    return row;
}



