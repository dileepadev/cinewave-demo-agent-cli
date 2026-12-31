# Changelog

All notable changes to this project are documented in this file.

Changes are organized into the following categories:

- **Added:** New features or functionality introduced to the project.
- **Changed:** Modifications to existing functionality that do not add new features.
- **Fixed:** Bug fixes that resolve issues or correct unintended behavior.
- **Removed:** Features or components that have been removed from the project.

## [Unreleased]

- Changes for the next release are available in development branches.

## [0.1.0-beta.1] - 2026-12-31

The first tagged version: the original code, with only the fixes it needs to install and start.

### Added

- `python app.py`: chat with CineAgent from the terminal on Azure AI Foundry, with tools for movies, halls, showtimes, seats and bookings from the core API.
- Scripts that delete agents and threads from the Azure project.

### Fixed

- The Azure packages are pinned to the 1.x line this code was written for. A fresh install picked 2.x, and the CLI stopped at start-up with `No module named 'azure.ai.agents'`.
- `requests` is a declared dependency.
- The license link points to this repository.

### Known issues

- It needs a paid Azure AI Foundry project.
- `config/delete_agents.py` and `config/delete_threads.py` delete **everything** in the Azure project when run without changes.
- The agent books and deletes without asking for confirmation.
- The agent code is a copy of the one in the agent API.

<!-- e.g., -->
<!-- Unreleased -->
<!-- v2.0.0 -->
<!-- v1.1.0 -->
<!-- v1.0.0 -->
<!-- v0.0.1 -->

[Unreleased]: https://github.com/dileepadev/cinewave-demo-agent-cli/branches
[0.1.0-beta.1]: https://github.com/dileepadev/cinewave-demo-agent-cli/releases/tag/v0.1.0-beta.1
