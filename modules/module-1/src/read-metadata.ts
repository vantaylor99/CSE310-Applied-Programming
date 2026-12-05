import { execFile } from "node:child_process";
const executiblePath = "C:/Users/jacob/Downloads/Programs/exiftool-13.65_64/exiftool-13.65_64/exiftool.exe"


export function readMetadata(filePath: string): Promise<string | null> {

    const argumentList = [
        "-json",
        "-G1",
        "-SubSecDateTimeOriginal",
        "-CreationDateValue",
        filePath
    ];
    return new Promise((resolve, reject) => {
        execFile(executiblePath, argumentList, (error, stdout, stderr) => {
            if (error) {
                console.error(`Could not read metadata: ${error.message}`);
                console.error(stderr);
                return reject(error);
            }

            const metadata = JSON.parse(stdout);
            const fileMetadata = metadata[0];

            console.log("Photo date:", fileMetadata["Composite:SubSecDateTimeOriginal"]);
            console.log("Video date:", fileMetadata["XML:CreationDateValue"]);
            const photoDate = fileMetadata["Composite:SubSecDateTimeOriginal"];
            const videoDate = fileMetadata["XML:CreationDateValue"];

            let capturedAt: string | null = null;

            if (typeof photoDate === "string") {
                capturedAt = photoDate
            } else if (typeof videoDate === "string") {
                capturedAt = videoDate
            }
            return resolve(capturedAt)
        });
    })
}

