# DocsFinder - Project Summary

## Overview
DocsFinder is a PyQt5-based desktop application that provides fast and efficient searching within document files. It supports searching across multiple document files simultaneously using parallel processing for improved performance.

## Project Structure

### Main Files
- `main.py` - Application entry point with initialization and loading screen management
- `requirements.txt` - Python dependencies

### Source Directory (`src/`)

#### Core Application Files
- `main_app.py` - Main application window and UI logic (DocsSearchApp class)
- `config.py` - Configuration and warning suppression settings
- `constants.py` - Application constants and default values

#### UI Components
- `loading_dialog.py` - Loading screen with progress indicators
- `search_exception_dialog_improved.py` - Advanced search exception configuration dialog
- `ui_components.py` - Reusable UI components
- `sheet_viewer.py` - Excel sheet viewing and data display
- `result_model.py` - QAbstractItemModel for virtual-scrolling result tree (QTreeView)

#### Search and Processing
- `search_worker.py` - Parallel search worker threads
- `search_utils.py` - Search utilities and helper functions
- `streaming_search.py` - Streaming search implementation
- `file_processor.py` - File processing and Excel handling
- `excel_utils.py` - Excel file utilities and data extraction

#### Data Management
- `app_settings.py` - Application settings management
- `file_cache.py` - File caching for performance optimization

### Additional Directories
- `config/` - Configuration files storage
- `icon/` - Application icons and resources
- `build/` - Build output directory
- `docs/` - Documentation
- `logs/` - Application logs
- `venv/` - Python virtual environment

## Key Features

### Search Capabilities
- **Multi-file search**: Search across multiple Excel files (.xlsx, .xls, .xlsm)
- **Search modes**: Exact match or partial match searching
- **Case sensitivity**: Optional case-sensitive search via icon button
- **Parallel processing**: Configurable worker threads for fast processing
- **Smart filtering**: Exclude rows where 'Unused' header columns have value of 1
- **Always-active search**: Search button remains active, with validation on execution

### User Interface
- **Loading screen**: Progress indication during application startup
- **File management**: Add individual files or entire folders with simplified path display
- **Results display**: Clickable search results with detailed row data (no row numbers)
- **Exception handling**: Advanced search exception configuration via icon buttons
- **Settings persistence**: Saves user preferences and last used directories
- **Modern UI controls**: Icon-based buttons for case sensitivity, filtering, and settings
- **Selection feedback**: Real-time selection status display below file explorer

### Performance Optimizations
- **File caching**: Caches Excel data for faster subsequent searches
- **Memory management**: Efficient handling of large Excel files
- **Warning suppression**: Eliminates pandas and library warnings for cleaner output

## Technical Architecture

### Dependencies
- **PyQt5**: GUI framework (≥5.15.0)
- **pandas**: Data manipulation (≥1.0.0)
- **numpy**: Numerical operations (≥1.18.0)
- **xlrd**: Excel reading support (≥1.2.0)
- **openpyxl**: Modern Excel file support (≥3.0.0)
- **pyinstaller**: Executable building (≥4.0)

### Design Patterns
- **MVC Architecture**: Separation of UI, logic, and data
- **Worker Threads**: Non-blocking search operations
- **Caching Strategy**: File-based caching for performance
- **Settings Management**: Centralized configuration handling

## Build and Deployment

### Development Setup
1. Install Python 3.6+
2. Install dependencies: `pip install -r requirements.txt`
3. Run application: `python main.py`

### Executable Creation
- Use included build scripts for creating standalone executables
- Supports both single-file and directory distribution modes

### Build Gotcha: locked files in `dist\`
One run of the built app leaves **5 `DocsFinder.exe` processes** (1 parent + 4 `multiprocessing` children). Closing the window — or killing only the parent PID — orphans the children, which keep handles on `dist\DocsFinder\_internal\*.dll`. `rmdir /s /q dist` then fails per file with "Access is denied", leaving a **half-deleted `dist\` that looks built but is missing packages** (PIL, docx, pptx, pdfminer, lxml, cryptography).

`build.bat` step `[2/4]` handles this: it stops only processes whose image path is under this folder's `dist\`, so a DocsFinder deployed elsewhere keeps running. If cleanup still fails, the script aborts with the locking PIDs listed instead of spamming errors and continuing.

### Distribution Size (`docs_finder.spec`)
The spec deliberately keeps the build small (~145MB vs ~326MB unoptimized). Do not undo these without measuring:
- **Never bundle `config/`.** At runtime the app resolves `config/` next to the executable (`main_app._get_filter_config_path`, `SettingsManager.__init__`) and creates it if absent. Adding `('config', 'config')` to `datas` ships the dev machine's `config/cache/` (100MB+) into `_internal/config`, where it is never read.
- **Qt runtime is trimmed post-Analysis.** `_excluded_dlls` drops the QML stack and OpenGL/ANGLE fallbacks; `_excluded_qt_plugins` keeps only `qwindows` + the image formats the icons use; translations are limited to ko/en. To restore any of it, remove the entry from the corresponding set in the spec.
  - If the app fails to start on a VM or RDP session with no GPU driver, remove `opengl32sw.dll` from `_excluded_dlls` first.
- **`excludes`** drops tkinter/matplotlib/scipy/etc. and the unused PyQt5 modules.
- **UPX is intentionally off** — packed executables draw antivirus/EDR false positives on corporate machines.

## Key Classes and Components

### DocsSearchApp (`main_app.py`)
- Main application window
- Handles user interactions and UI events
- Manages search operations and results display
- Integrates with all other components

### ParallelSearchWorker (`search_worker.py`)
- Implements threaded search operations
- Handles multiple Excel files simultaneously
- Reports progress and results back to UI
- Sends the search settings with every file task. Do not move them to a process global: workers may miss an update

### LoadingDialog (`loading_dialog.py`)
- Displays application startup progress
- Provides user feedback during initialization
- Automatically closes when startup completes

### SearchExceptionDialogImproved (`search_exception_dialog_improved.py`)
- Advanced search filtering configuration
- Header-based exclusion rules
- Condition-based filtering options

## Development Notes

### Code Quality
- Warning suppression configured in `config.py`
- Optimized imports and initialization in `main.py`
- Removed all test files and duplicate code for production
- Consistent error handling throughout application

### Performance Considerations
- Uses multiprocessing for CPU-intensive operations
- Implements file caching to avoid re-reading Excel files
- Lazy loading of UI components
- Memory-efficient data handling

### Maintenance
- Settings are saved to `config/docs_finder_settings.txt`
- Logs are stored in `logs/` directory
- All user preferences persist between sessions
- Clear separation of concerns for easy maintenance

## Usage Workflow
1. Launch application (loading screen appears if needed)
2. Add Excel files or folders using UI buttons
3. Enter search term and select search mode
4. Configure parallel processing settings
5. Execute search operation
6. View results and click for detailed row data
7. Use search exceptions for advanced filtering

This application provides a robust, user-friendly solution for searching across Excel files with enterprise-level performance and features.