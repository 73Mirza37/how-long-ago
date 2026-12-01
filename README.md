# How Long Ago? ⏳

A simple yet powerful desktop application built with Python and Tkinter that calculates the exact time elapsed between a past date and the present moment. It supports multiple calendar systems, customizable themes, and background images.

## ✨ Features

- **Multi-Calendar Support**: Enter dates in Gregorian (Miladi), Jalali (Shamsi), or Hijri (Qamari) calendars. The app automatically converts them to a common base for accurate calculation.
- **Precise Time Difference**: Displays the difference in years, months, days, hours, minutes, and seconds.
- **Optional Fields**: Only the year is required. Month, day, and time default to the first day and midnight if left empty.
- **Customizable Appearance**: Change background color, card color, accent color, text color, and more via the built-in settings panel.
- **Background Image**: Set any PNG, JPG, or GIF image as the application background.
- **Persistent Settings**: All theme changes and the selected background image are saved automatically and restored on the next launch.
- **First-Run Setup**: On the first launch, the app asks you to choose a folder where it will store its configuration files.

## 🚀 Getting Started

### Prerequisites

- Python 3.8 or higher
- The following Python packages (install via pip):

```bash
pip install jdatetime waxt pillow
