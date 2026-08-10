# Character Creator 5 / iClone 8 Export Pipeline Plan

## Executive Summary

This document describes the automated pipeline for exporting characters from Reallusion Character Creator 5 (CC5) through iClone 8 to a git repository for consumption by game engines (Unity, Unreal) and web platforms.

**Key Constraint**: CC5 has no scripting API. Bone reduction and LOD must be done manually in CC5 before automation takes over in iClone 8.

---

## Architecture Overview

```
┌──────────────────────────────────────────────────────────────────────────────┐
│                                                                              │
│  ┌─────────┐     ┌─────────┐     ┌─────────────────────────────────────────┐ │
│  │   CC5   │────>│ iClone  │────>│ Python Plugin                          │ │
│  │ MANUAL  │     │ MANUAL  │     │                                         │ │
│  │         │     │ (1 clk) │     │  ┌─────────────────────────────────┐    │ │
│  │ InstaLOD│     │         │     │  │ batch_exporter.py               │    │ │
│  │ per     │     │ Send to │     │  │   └─> export FBX/GLB            │    │ │
│  │ variant │     │ iClone  │     │  │       └─> staging/              │    │ │
│  └─────────┘     └─────────┘     │  └────────────────┬────────────────┘    │ │
│                                  │                   │                      │ │
│                                  │                   ▼                      │ │
│                                  │  ┌─────────────────────────────────┐    │ │
│                                  │  │ git_publisher.py                │    │ │
│                                  │  │   1. git pull                   │    │ │
│                                  │  │   2. copy files                 │    │ │
│                                  │  │   3. update manifest            │    │ │
│                                  │  │   4. git add                    │    │ │
│                                  │  │   5. git commit                 │    │ │
│                                  │  │   6. git push                   │    │ │
│                                  │  └────────────────┬────────────────┘    │ │
│                                  │                   │                      │ │
│                                  └───────────────────┼──────────────────────┘ │
│                                                      │                        │
│                                                      ▼                        │
│  ┌───────────────────────────────────────────────────────────────────────┐   │
│  │                         GIT REMOTE                                    │   │
│  │                    (GitHub / GitLab / etc)                            │   │
│  │                                                                       │   │
│  │   character-assets.git                                                │   │
│  │   ├── characters/hero/desktop/hero.fbx    (LFS)                       │   │
│  │   ├── characters/hero/mobile/hero.fbx     (LFS)                       │   │
│  │   ├── characters/hero/web/hero.glb        (LFS)                       │   │
│  │   └── manifest.json                                                   │   │
│  │                                                                       │   │
│  └───────────────────────────────────────────────────────────────────────┘   │
│                                                      │                        │
│                                                      ▼                        │
│  ┌───────────────────────────────────────────────────────────────────────┐   │
│  │                      CONSUMERS                                        │   │
│  │                                                                       │   │
│  │   Unity Project         Unreal Project         Web App                │   │
│  │   (git submodule        (git clone)            (fetch GLB             │   │
│  │    or package)                                  from CDN)             │   │
│  │                                                                       │   │
│  └───────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
└──────────────────────────────────────────────────────────────────────────────┘
```

---

## Directory Structure

```
/CharacterPipeline/                     # Local working directory
│
├── 01_CC5_Projects/                    # CC5 source files (NOT in git)
│   └── hero_character.ccProject
│
├── 02_iClone_Projects/                 # iClone projects (NOT in git)
│   └── hero_variants.iProject
│
├── 03_iClone_Plugin/                   # Automation scripts
│   ├── main.py                         # Plugin entry point
│   ├── batch_exporter.py               # Core export logic
│   ├── platform_configs.py             # Platform definitions
│   ├── git_publisher.py                # Git operations
│   └── export_manifest.json            # Configuration
│
└── 04_Exports/                         # Temp staging (NOT in git)
    └── [temporary export files]


/CharacterAssets/                       # SEPARATE GIT REPO
│                                       # (git clone from remote)
├── .git/
├── .gitattributes                      # LFS config
├── .gitignore
│
├── characters/
│   ├── hero/
│   │   ├── desktop/
│   │   │   ├── hero.fbx                # LFS tracked
│   │   │   └── textures/
│   │   │       ├── diffuse.png         # LFS tracked
│   │   │       └── normal.png
│   │   ├── mobile/
│   │   │   ├── hero.fbx
│   │   │   └── textures/
│   │   └── web/
│   │       └── hero.glb
│   │
│   └── villain/
│       └── ...
│
└── manifest.json                       # What's in this repo
```

---

## Step-by-Step Workflow

### PHASE 1: Character Preparation in CC5 (MANUAL)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ STEP 1: Create/Open character in CC5                                        │
├─────────────────────────────────────────────────────────────────────────────┤
│ Source: 01_CC5_Projects/hero_character.ccProject                            │
│ Action: Human opens CC5, loads project                                      │
│ Time: ~30 seconds                                                           │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│ STEP 2: Run InstaLOD for bone reduction (STILL MANUAL)                      │
├─────────────────────────────────────────────────────────────────────────────┤
│ Action: Plugin > InstaLOD > Optimize                                        │
│                                                                             │
│ You must create SEPARATE CHARACTERS for each bone config:                   │
│                                                                             │
│   hero_character_desktop   → 101 bones (Standard)                           │
│   hero_character_mobile    → 22 bones (Performance)                         │
│   hero_character_vr        → 54 bones (Intermediate)                        │
│                                                                             │
│ WHY: iClone API cannot reduce bones. Must be baked in CC5.                  │
│                                                                             │
│ Fragility:                                                                  │
│   - InstaLOD requires separate license                                      │
│   - Each variant is a separate character file                               │
│   - Manual repetition per variant                                           │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│ STEP 3: Send to iClone (ONE CLICK PER VARIANT)                              │
├─────────────────────────────────────────────────────────────────────────────┤
│ Action: File > Send to iClone                                               │
│                                                                             │
│ This opens iClone 8 with the character loaded.                              │
│ Repeat for each variant (desktop, mobile, vr).                              │
│                                                                             │
│ Result: Characters appear in iClone scene                                   │
│                                                                             │
│ Save project: 02_iClone_Projects/hero_variants.iProject                     │
│   Contains: hero_character_desktop                                          │
│             hero_character_mobile                                           │
│             hero_character_vr                                               │
│                                                                             │
│ Time: ~2 minutes per variant (loading time)                                 │
│                                                                             │
│ Fragility:                                                                  │
│   - Each "Send to iClone" is a separate action                              │
│   - Can batch by sending all variants, then saving one .iProject            │
└─────────────────────────────────────────────────────────────────────────────┘
```

### PHASE 2: Automated Export via iClone Python (AUTOMATED)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ STEP 4: Plugin auto-loads when iClone starts                                │
├─────────────────────────────────────────────────────────────────────────────┤
│ Location: C:\Program Files\Reallusion\iClone 8\Bin64\OpenPlugin\            │
│           AnaPipeline\                                                      │
│           └── main.py                                                       │
│                                                                             │
│ OR symlink to your project:                                                 │
│   mklink /D "C:\...\OpenPlugin\AnaPipeline"                                 │
│          "D:\CharacterPipeline\03_iClone_Plugin"                            │
│                                                                             │
│ On iClone launch:                                                           │
│   1. iClone scans OpenPlugin/ directory                                     │
│   2. Finds main.py                                                          │
│   3. Calls initialize_plugin()                                              │
│   4. Plugin registers menu item / UI button                                 │
│                                                                             │
│ Fragility:                                                                  │
│   - Plugin path is hardcoded to iClone install location                     │
│   - iClone updates may reset OpenPlugin folder                              │
│   - Symlink requires admin rights on Windows                                │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│ STEP 5: Human triggers export (ONE CLICK)                                   │
├─────────────────────────────────────────────────────────────────────────────┤
│ Menu: Plugins > Ana Pipeline > Export & Publish to Git                      │
│                                                                             │
│ This single action triggers the entire automated pipeline:                  │
│   1. Export all variants to all platforms                                   │
│   2. Validate exports                                                       │
│   3. Copy to git repo                                                       │
│   4. Commit with structured message                                         │
│   5. Push to remote                                                         │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│ STEP 6: Python script reads manifest, exports all variants                  │
├─────────────────────────────────────────────────────────────────────────────┤
│ Script: batch_exporter.py                                                   │
│ Config: export_manifest.json                                                │
│                                                                             │
│ EXECUTION FLOW:                                                             │
│                                                                             │
│   1. Load export_manifest.json                                              │
│   2. Get all avatars in scene: RLPy.RScene.GetAvatars()                     │
│   3. For each avatar in manifest:                                           │
│      a. Find avatar by name                                                 │
│      b. For each platform in avatar's platform list:                        │
│         - Load platform config (texture size, format, options)              │
│         - Build export path                                                 │
│         - Call RLPy.RFileIO.ExportFbxFile() or ExportGlbFile()              │
│   4. Write export_results.json                                              │
│                                                                             │
│ Fragility:                                                                  │
│   - Avatar name in scene must EXACTLY match manifest                        │
│   - If character was renamed in iClone, export fails                        │
│   - No way to validate bone count from API                                  │
└─────────────────────────────────────────────────────────────────────────────┘
```

### PHASE 3: Git Operations (AUTOMATED)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ STEP 7: Git publisher executes                                              │
├─────────────────────────────────────────────────────────────────────────────┤
│ Script: git_publisher.py                                                    │
│                                                                             │
│ SEQUENCE:                                                                   │
│                                                                             │
│   1. PULL LATEST                                                            │
│      cd /CharacterAssets                                                    │
│      git pull origin main                                                   │
│      Fragility: Merge conflicts if someone else pushed                      │
│                                                                             │
│   2. COPY EXPORTS TO REPO                                                   │
│      Source: staging/unity/desktop/hero_character.fbx                       │
│      Dest:   /CharacterAssets/characters/hero/desktop/hero.fbx              │
│                                                                             │
│   3. UPDATE MANIFEST                                                        │
│      /CharacterAssets/manifest.json                                         │
│                                                                             │
│   4. STAGE FILES                                                            │
│      git add characters/hero/                                               │
│      git add manifest.json                                                  │
│                                                                             │
│   5. COMMIT                                                                 │
│      git commit -m "chore(assets): update hero character exports            │
│                                                                             │
│      Variants updated:                                                      │
│      - desktop: 101 bones, 4096 textures                                    │
│      - mobile: 22 bones, 1024 textures                                      │
│      - web: GLB format                                                      │
│                                                                             │
│      Exported: 2024-01-15T14:32:00Z"                                        │
│                                                                             │
│   6. PUSH                                                                   │
│      git push origin main                                                   │
│      Fragility: Push rejected if remote changed                             │
│      Mitigation: Pull --rebase, retry once                                  │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Platform Configurations

| Platform | Format | Texture Size | Bone Preset | Use Case |
|----------|--------|--------------|-------------|----------|
| unity_desktop | FBX | 4096 | Standard (101) | PC/Console |
| unity_mobile | FBX | 1024 | Performance (22) | Mobile devices |
| unity_vr | FBX | 2048 | Intermediate (54) | VR headsets |
| unreal | FBX | 4096 | Standard (101) | Unreal Engine |
| web | GLB | 1024 | Performance (22) | Web viewers |

---

## Bone Reduction Presets (CC5 InstaLOD)

| Preset | Bone Count | Use Case |
|--------|------------|----------|
| Standard | 101 | Best visual quality |
| Intermediate | 54 | Balanced (VR) |
| Performance | 22 | Mobile/crowd |

---

## Configuration File: export_manifest.json

```json
{
  "staging_dir": "D:/CharacterPipeline/Exports",

  "git": {
    "repo_path": "D:/CharacterAssets",
    "remote": "origin",
    "branch": "main",
    "auto_push": true
  },

  "characters": {
    "hero_character_desktop": {
      "character_name": "hero",
      "variant": "desktop",
      "bones": 101,
      "platforms": ["unity_desktop", "unreal"]
    },
    "hero_character_mobile": {
      "character_name": "hero",
      "variant": "mobile",
      "bones": 22,
      "platforms": ["unity_mobile", "web"]
    }
  },

  "platform_to_folder": {
    "unity_desktop": "desktop",
    "unity_mobile": "mobile",
    "unreal": "unreal",
    "web": "web"
  }
}
```

---

## Failure Modes & Recovery

### Git pull has merge conflict

| | |
|-|-|
| **Cause** | Someone else pushed changes to same character |
| **Detection** | git pull returns non-zero exit code |
| **Recovery** | Script aborts, exports remain in staging, human resolves conflict |

### Git push rejected

| | |
|-|-|
| **Cause** | Someone pushed between our pull and push |
| **Detection** | git push returns non-zero exit code |
| **Recovery** | Script attempts pull --rebase, retries push once |

### LFS not installed or quota exceeded

| | |
|-|-|
| **Cause** | git lfs not installed, or hosting quota hit |
| **Detection** | Push fails with LFS error message |
| **Recovery** | Install LFS, increase quota, or self-host LFS server |

### Nothing to commit

| | |
|-|-|
| **Cause** | Re-exported same character without changes |
| **Detection** | git status shows no changes |
| **Recovery** | Script skips commit, exits successfully |

### Export succeeded but git repo not found

| | |
|-|-|
| **Cause** | repo_path in config is wrong |
| **Detection** | os.path.exists(repo_path/.git) returns False |
| **Recovery** | Script aborts, exports remain in staging |

---

## Fragility Summary Table

| Step | What | Manual/Auto | Fragility | Mitigation |
|------|------|-------------|-----------|------------|
| 1 | Open CC5 project | Manual | Low | - |
| 2 | Run InstaLOD | **Manual** | **High** | Checklist, naming convention |
| 3 | Send to iClone | Manual | Medium | Batch all variants to one .iProject |
| 4 | Plugin loads | Auto | Medium | Symlink, version pin |
| 5 | Trigger export | Manual (1 click) | Low | Hotkey |
| 6 | Batch export | **Auto** | Medium | Validate scene before export |
| 7 | Git pull | Auto | Medium | Abort on conflict |
| 8 | Copy files | Auto | Low | Checksums |
| 9 | Git commit | Auto | Low | Skip if no changes |
| 10 | Git push | Auto | Medium | Rebase retry |

---

## The Remaining Manual Work

```
┌─────────────────────────────────────────────────────────────────────────────┐
│  STILL MANUAL (cannot automate):                                            │
├─────────────────────────────────────────────────────────────────────────────┤
│  1. InstaLOD bone reduction in CC5 (per variant)                            │
│  2. "Send to iClone" click (per variant)                                    │
│  3. Save .iProject with all variants                                        │
│  4. One-click to trigger export in iClone                                   │
├─────────────────────────────────────────────────────────────────────────────┤
│  TOTAL MANUAL TIME PER CHARACTER:                                           │
│  - 3 variants × 2 min InstaLOD = 6 min                                      │
│  - 3 variants × 1 min Send to iClone = 3 min                                │
│  - 1 click to export = 5 sec                                                │
│  ≈ 10 minutes manual work per character                                     │
│                                                                             │
│  AUTOMATED:                                                                 │
│  - Export to all platforms (3 variants × 4 platforms = 12 files)            │
│  - Validation                                                               │
│  - Copy to git repo                                                         │
│  - Git commit & push                                                        │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## iClone 8 Python API Reference

### Key Export Functions

```python
# FBX Export
RLPy.RFileIO.ExportFbxFile(
    avatar,              # RIAvatar object
    output_path,         # String: full file path
    options1,            # EExportFbxOptions flags
    options2,            # EExportFbxOptions2 flags
    options3,            # EExportFbxOptions3 flags
    texture_size,        # EExportTextureSize enum
    texture_format,      # EExportTextureFormat enum
    animation_path       # String: optional animation file
)

# GLB Export (Experimental)
RLPy.RFileIO.ExportGlbFile(
    avatar,
    output_path,
    glb_settings,        # RExportGlbSetting object
    glb_options          # Export options
)
```

### Getting Avatars

```python
# Get all standard avatars
avatars = RLPy.RScene.GetAvatars(RLPy.EAvatarType_Standard)

# Find by name
avatar = RLPy.RScene.FindObject(RLPy.EObjectType_Avatar, "CharacterName")

# Get avatar info
name = avatar.GetName()
skeleton = avatar.GetSkeletonComponent()
bones = skeleton.GetSkinBones()
bone_count = len(bones)
```

### Export Option Flags

```python
# Options 1
RLPy.EExportFbxOptions_AutoSkinRigidMesh
RLPy.EExportFbxOptions_RemoveHiddenMesh
RLPy.EExportFbxOptions_RemoveEyelash
RLPy.EExportFbxOptions_ExportPbrTextureAsImageInFormatDirectory

# Options 2
RLPy.EExportFbxOptions2_UnityPreset
RLPy.EExportFbxOptions2_UnrealPreset
RLPy.EExportFbxOptions2_UnrealEngine4BoneAxis
RLPy.EExportFbxOptions2_UnrealIkBone
RLPy.EExportFbxOptions2_RenameDuplicateBoneName

# Texture Size
RLPy.EExportTextureSize_1024
RLPy.EExportTextureSize_2048
RLPy.EExportTextureSize_4096
```

---

## Git LFS Setup

### Required .gitattributes

```gitattributes
*.fbx filter=lfs diff=lfs merge=lfs -text
*.glb filter=lfs diff=lfs merge=lfs -text
*.png filter=lfs diff=lfs merge=lfs -text
*.jpg filter=lfs diff=lfs merge=lfs -text
*.tga filter=lfs diff=lfs merge=lfs -text
```

### Initial Setup Commands

```bash
git init
git lfs install
git lfs track "*.fbx"
git lfs track "*.glb"
git lfs track "*.png"
git add .gitattributes
git commit -m "chore: setup LFS"
git remote add origin git@github.com:org/repo.git
git push -u origin main
```

---

## API Limitations (Cannot Automate)

| Feature | Available in API? |
|---------|-------------------|
| Export FBX | ✓ Yes |
| Export GLB | ✓ Experimental |
| Export USD | ✓ Yes |
| Reduce bone count | ✗ No |
| Generate LOD | ✗ No |
| Run InstaLOD | ✗ No |
| Mesh editing | ✗ No |
| Save iClone formats | ✗ No |
