import { readMetadata } from "../read-metadata";

// const photoPath =
//     "C:/repos/school/CSE310-Applied-Programming/local-samples/camera-card/DCIM/100MSDCF/DSC00001.ARW";
// const testPath = photoPath;

const videoPath =
    "C:/repos/school/CSE310-Applied-Programming/local-samples/camera-card/PRIVATE/M4ROOT/CLIP/C0007.MP4";
const testPath = videoPath;

// const textPath =
//     "C:/repos/school/CSE310-Applied-Programming/modules/module-3/test-assets/source/new-file.txt";
// const testPath = textPath;


readMetadata(testPath).then((capturedAt) => {
    console.log(`Capture date: ${capturedAt}`);
}).catch((error) => {
    console.error(`Metadata test failed: ${error}`)
})