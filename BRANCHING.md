# Git Branching Strategy

## Main Branches

- `main`: Stable and release-ready code.
- `develop`: Integration branch for completed features.

## Feature Branches

Features are developed independently using feature branches:

- `feature/frontend`
- `feature/backend`
- `feature/database`
- `feature/compose`
- `feature/docs`

## Workflow

1. Create a feature branch from `develop`.
2. Implement and test the changes.
3. Commit changes with meaningful messages.
4. Push the feature branch to GitHub.
5. Open a Pull Request targeting `develop`.
6. Review and merge the Pull Request.
7. Merge tested `develop` changes into `main` for release.

## Release Strategy

- `main` contains stable code.
- Releases are marked using Git tags.
- Version tags follow semantic versioning (for example, `v1.0.0`).
