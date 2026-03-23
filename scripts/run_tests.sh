#!/bin/bash
# /scripts/run_tests.sh
# Run all unit tests and integration tests.

echo "Running all tests..."

# Add the project root directory to the PYTHONPATH so that pytest can correctly locate the app module
export PYTHONPATH="..:$PYTHONPATH"

# Call pytest
# -v: verbose, displays detailed information
# -s: shows the print statements in the test functions in the output
pytest ../tests -v -s

echo "Test run finished."
# 在 Linux 中，通常不需要 pause 命令，如果需要等待用户输入，可以使用 read
# read -p "Press Enter to continue..."