#ifndef UNICODE
#define UNICODE
#endif
#ifndef _UNICODE
#define _UNICODE
#endif
#include <windows.h>
#include <errno.h>
#include <io.h>
#include <process.h>
#include <stdio.h>
#include <stdlib.h>
#include <wchar.h>

#define PATH_CAPACITY 32768

static wchar_t *quote_argument(const wchar_t *argument)
{
    size_t length = wcslen(argument);
    wchar_t *quoted = malloc((2 * length + 3) * sizeof(*quoted));
    wchar_t *out = quoted;
    const wchar_t *p = argument;
    size_t slashes;
    size_t i;

    if (quoted == NULL) {
        return NULL;
    }
    *out++ = L'"';
    for (;;) {
        slashes = 0;
        while (*p == L'\\') {
            ++slashes;
            ++p;
        }
        if (*p == L'\0' || *p == L'"') {
            for (i = 0; i < 2 * slashes; ++i) {
                *out++ = L'\\';
            }
            if (*p == L'\0') {
                break;
            }
            *out++ = L'\\';
        } else {
            for (i = 0; i < slashes; ++i) {
                *out++ = L'\\';
            }
        }
        *out++ = *p++;
    }
    *out++ = L'"';
    *out = L'\0';
    return quoted;
}

static int finish(int code)
{
    DWORD processes[2];
    if (_isatty(_fileno(stdin)) && GetConsoleProcessList(processes, 2) == 1) {
        wprintf(L"\nPress Enter to close this window.");
        (void)getwchar();
    }
    return code;
}

int wmain(int argc, wchar_t **argv)
{
    wchar_t directory[PATH_CAPACITY];
    wchar_t script[PATH_CAPACITY];
    wchar_t python[PATH_CAPACITY];
    wchar_t output[PATH_CAPACITY];
    const wchar_t *selected_python;
    wchar_t *separator;
    DWORD length;
    SYSTEMTIME now;
    intptr_t result;
    int spawn_error;
    int use_launcher = 0;
    wchar_t *quoted_python;
    wchar_t *quoted_script;
    wchar_t *quoted_output;

    if (argc > 2) {
        fwprintf(stderr, L"Usage: cad_launcher.exe [new-output-directory]\n");
        return finish(1);
    }
    length = GetModuleFileNameW(NULL, directory, PATH_CAPACITY);
    if (length == 0 || length >= PATH_CAPACITY) {
        fwprintf(stderr, L"Unable to locate the launcher.\n");
        return finish(1);
    }
    separator = wcsrchr(directory, L'\\');
    if (separator == NULL) {
        fwprintf(stderr, L"Unable to locate the launcher directory.\n");
        return finish(1);
    }
    *separator = L'\0';
    if (swprintf(script, PATH_CAPACITY, L"%ls\\generate_cad.py", directory) < 0 ||
        swprintf(python, PATH_CAPACITY, L"%ls\\.venv\\Scripts\\python.exe", directory) < 0) {
        fwprintf(stderr, L"The launcher path is too long.\n");
        return finish(1);
    }
    if (GetFileAttributesW(script) == INVALID_FILE_ATTRIBUTES) {
        fwprintf(stderr, L"generate_cad.py must be beside the launcher.\n");
        return finish(1);
    }
    if (argc == 2) {
        if (wcslen(argv[1]) >= PATH_CAPACITY) {
            fwprintf(stderr, L"The output path is too long.\n");
            return finish(1);
        }
        wcscpy(output, argv[1]);
    } else {
        GetLocalTime(&now);
        if (swprintf(output, PATH_CAPACITY,
                     L"%ls\\cad-output-%04u%02u%02u-%02u%02u%02u",
                     directory, now.wYear, now.wMonth, now.wDay,
                     now.wHour, now.wMinute, now.wSecond) < 0) {
            fwprintf(stderr, L"The output path is too long.\n");
            return finish(1);
        }
    }

    selected_python = _wgetenv(L"CAD_PYTHON");
    if (selected_python == NULL || selected_python[0] == L'\0') {
        if (GetFileAttributesW(python) != INVALID_FILE_ATTRIBUTES) {
            selected_python = python;
        } else {
            selected_python = L"py.exe";
            use_launcher = 1;
        }
    }
    quoted_python = quote_argument(selected_python);
    quoted_script = quote_argument(script);
    quoted_output = quote_argument(output);
    if (quoted_python == NULL || quoted_script == NULL || quoted_output == NULL) {
        free(quoted_python);
        free(quoted_script);
        free(quoted_output);
        fwprintf(stderr, L"Not enough memory to start Python.\n");
        return finish(1);
    }
    if (use_launcher) {
        const wchar_t *args[] = {quoted_python, L"-3", quoted_script, quoted_output, NULL};
        result = _wspawnvp(_P_WAIT, selected_python, args);
    } else {
        const wchar_t *args[] = {quoted_python, quoted_script, quoted_output, NULL};
        result = _wspawnvp(_P_WAIT, selected_python, args);
    }
    spawn_error = errno;
    free(quoted_python);
    free(quoted_script);
    free(quoted_output);
    if (result == -1) {
        fwprintf(stderr, L"Could not start Python (error %d). See README.md for setup.\n", spawn_error);
        return finish(1);
    }
    if (result != 0) {
        fwprintf(stderr, L"CAD generation failed with exit code %lld. See output above.\n",
                 (long long)result);
        return finish(1);
    }
    wprintf(L"\nCAD output: %ls\n", output);
    return finish(0);
}
