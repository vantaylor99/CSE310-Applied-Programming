// Build your module project here as you learn.
import { DirectoryScanner } from "./read-files";
import { writeCSV } from "./create-csv";

const testFolderScan = new DirectoryScanner("modules/module-1/Parent Folder");
const emptyFolderScan = new DirectoryScanner("modules/module-1/Parent Folder/Child Folder 1/Empty Folder");
const fakeFolderScan = new DirectoryScanner("C:/repos/school/fakeFolder");
const cameraScan = new DirectoryScanner("local-samples/camera-card");

emptyFolderScan.displayResults().catch(console.error)
testFolderScan.displayResults().catch(console.error)

async function exportInventory(): Promise<void> {
    const outputPath = "local-samples/camera-inventory.csv";
    const items = await cameraScan.analyzeResults();
    const rows = cameraScan.collectCsvRows(items);
    await writeCSV(outputPath, rows);
    console.log(`Wrote ${rows.length} inventory rows to ${outputPath}`);
}

exportInventory().catch((error: unknown) => {
    console.error(error);
    process.exitCode = 1;
});

fakeFolderScan.displayResults().catch((error: unknown) => {
    if (error instanceof Error
        &&
        "code" in error
    ) {
        if (error.code === "ENOENT") {
            console.log(`
Unable to scan: directory not found.
Path: ${fakeFolderScan.path}        
        `)
        }
        else {
            console.log(`
An unknown error has occurred.
Error code: ${error.code}
${error.message}
${error.cause}
${error.stack}
                `)
        }
    }
})


