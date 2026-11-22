// Build your module project here as you learn.
import { DirectoryScanner } from "./read-files";
import { writeCSV } from "./create-csv";

const emptyFolderScan = new DirectoryScanner("modules/module-1/Parent Folder/Child Folder 1/Empty Folder");
const testFolderScan = new DirectoryScanner("modules/module-1/Parent Folder");
const fakeFolderScan = new DirectoryScanner("C:/repos/school/fakeFolder");

emptyFolderScan.displayResults().catch(console.error)
testFolderScan.displayResults().catch(console.error)

async function exportTestInventory(): Promise<void> {
    const outputPath = "modules/module-1/practice/inventory-tests.csv";
    const items = await testFolderScan.analyzeResults();
    const rows = testFolderScan.collectCsvRows(items);
    await writeCSV(outputPath, rows);
    console.log(`Wrote ${rows.length} inventory rows to ${outputPath}`);
}

exportTestInventory().catch((error: unknown) => {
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


