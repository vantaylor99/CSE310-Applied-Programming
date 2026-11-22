from pathlib import Path
from sys import argv

import pandas as pd
import matplotlib.pyplot as plt

# Configuration
SCRIPT_FOLDER = Path(__file__).resolve().parent
DEFAULT_OUTPUT_FOLDER = SCRIPT_FOLDER / "output"
LARGE_VIDEO_THRESHOLD_BYTES = 500_000_000


# Helper functions
def getOutputFolder():
    while True:
        answer = input("Use the default output folder? [Y/n] ").strip().lower()

        if answer in ("y", ""):
            return DEFAULT_OUTPUT_FOLDER

        if answer == "n":
            path_input = input("Enter the output folder path: ").strip().strip('"')
            folder = Path(path_input)

            if path_input and folder.is_dir():
                return folder

            print(f"Directory not found: {folder}")
            print(f"Relative paths start from: {Path.cwd()}")
        else:
            print("Please enter y or n.")


def findLargeFiles(threshold_bytes, dataframe):
    is_large = dataframe["size_bytes"] > threshold_bytes
    return is_large


def calculateDirectoryTotals(inventory_df: pd.DataFrame):
    return inventory_df["total_bytes"].sum()


def calculateTotalShareOfRoot(directory_total: pd.Series, root_total: float):
    if root_total > 0:
        percentages = directory_total / root_total * 100
        return percentages.round(3)

def createBarGraphFromDF(df: pd.DataFrame, x_axis, y_axis, legendTF: bool, title, x_lable=None, y_lable=None):
    ax = df.plot.bar(x=x_axis, y=y_axis, legend=legendTF)

    ax.set_title(title)
    ax.set_xlabel(x_lable)
    ax.set_ylabel(y_lable)

    plt.tight_layout()
    return ax.figure

# Program workflow
def main():
    # Choose the output folder and input inventory.
    output_folder = getOutputFolder().resolve()

    if len(argv) > 1:
        inventory_path = Path(argv[1])
    else:
        inventory_path = SCRIPT_FOLDER / "inventory.csv"

    # Load and normalize the file inventory.
    df = pd.read_csv(inventory_path)
    lowercase_extensions = df["extension"].str.lower()
    df["extension"] = lowercase_extensions

    # Summarize storage by extension.
    summary = df.groupby("extension", dropna=False).agg(
        total_bytes=("size_bytes", "sum"),
        median_bytes=("size_bytes", "median"),
        total_files=("extension", "size"),
    )
    summary = summary.sort_values(
        "total_bytes", ascending=False
    ).reset_index()

    root_total = calculateDirectoryTotals(summary)
    summary["percent_of_root"] = calculateTotalShareOfRoot(
        summary["total_bytes"], root_total
    )

    # Calculate each file's share before filtering the inventory.
    df["percent_of_root"] = calculateTotalShareOfRoot(
        df["size_bytes"], root_total
    )

    # Build the photo, video, and large-video reports.
    is_image = df["extension"].isin([".jpg", ".arw", ".hif"])
    images_df = df[is_image].reset_index(drop=True)

    is_video = df["extension"].isin([".mov", ".mp4"])
    videos_df = df[is_video].reset_index(drop=True)

    is_large = findLargeFiles(LARGE_VIDEO_THRESHOLD_BYTES, videos_df)
    large_videos_df = videos_df[is_large].reset_index(drop=True)

    print(df)
    print(images_df)
    print(videos_df)
    print(large_videos_df)

    # Build reports
    summary_figure = createBarGraphFromDF(summary, "extension",  "total_bytes", False, "Storage By Extension", "Extension", "Total size (bytes)")
    images_figure = createBarGraphFromDF(images_df,         "relative_path",  "size_bytes", False, "Storage By Path", "Relative Path", "Total size (bytes)")
    videos_figure = createBarGraphFromDF(videos_df,         "relative_path",  "size_bytes", False, "Storage By Path", "Relative Path", "Total size (bytes)")
    large_videos_figure = createBarGraphFromDF(large_videos_df,   "relative_path",  "size_bytes", False, "Storage By Path", "Relative Path", "Total size (bytes)")

    # Write the reports to the selected folder and the default folder.
    folders = [output_folder]

    if DEFAULT_OUTPUT_FOLDER != output_folder:
        folders.append(DEFAULT_OUTPUT_FOLDER)

    for folder in folders:
        folder.mkdir(parents=True, exist_ok=True)
        images_df.to_csv(folder / "photos.csv", index=False)
        videos_df.to_csv(folder / "videos.csv", index=False)
        large_videos_df.to_csv(folder / "large_videos.csv", index=False)
        summary.to_csv(folder / "summary.csv", index=False)
        summary_figure.savefig(folder / "storage_by_extension.png", dpi=150)
        images_figure.savefig(folder / "storage_by_image.png", dpi=150)
        videos_figure.savefig(folder / "storage_by_video.png", dpi=150)
        large_videos_figure.savefig(folder / "storage_by_large_videos.png", dpi=150)



if __name__ == "__main__":
    main()
