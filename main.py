import icalendar
import re
import argparse
import os
from pathlib import Path


writen_task = 'ממ"ן'
computer_task = 'ממ"ח'


def rename_ics_events(input_path: Path, output_path: Path):
    with open(os.path.expanduser(input_path), "r", encoding="utf-8") as f:
        calendar = icalendar.Calendar.from_ical(f.read())

    for event in calendar.events:
        description: str = str(event["DESCRIPTION"]) or ""
        summary: str = str(event["SUMMARY"]) or ""

        task_type = None
        if writen_task in summary:
            task_type = writen_task
        if computer_task in summary:
            task_type = computer_task

        if task_type is None:
            raise ValueError("task type not found")

        # extract course name and task number from description
        course_match = re.search(r"קורס\s+(.+?)\s*\(\d+\)", description)
        task_match = re.search(r"מטלה\s*(\d+)", description)

        if not course_match:
            raise ValueError("course name not found")
        course_name = course_match.group(1).strip()

        if not task_match:
            raise ValueError("task number not found")
        task_number = task_match.group(1)

        sum_text = f"{task_type} {task_number} - {course_name}"
        new_summary = icalendar.vText(sum_text)

        new_summary.params["language"] = "he"
        event["SUMMARY"] = new_summary

    # Write updated calendar back to file
    out = calendar.to_ical().decode("utf-8")
    with open(os.path.expanduser(output_path), "w", encoding="utf-8") as f:
        f.writelines(out)

    print(f"✅ Updated ICS saved to: {output_path}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("filenames", nargs="*", help="List of filenames to process")
    args = parser.parse_args()
    files: list[str] = args.filenames
    for f_path in files:
        if not os.path.isfile(f_path):
            raise ValueError(f"file does not exist: {f_path}")

    if not files is []:
        rename_ics_events("./tasks_nov.ics", "./out.ics")

    for f_path in args.filenames:
        rename_ics_events(f_path, f_path)


if __name__ == "__main__":
    main()
