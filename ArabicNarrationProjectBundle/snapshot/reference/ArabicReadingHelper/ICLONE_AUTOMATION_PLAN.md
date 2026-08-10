# iClone Automation Plan

> **Scope:** This document covers only the automated portion of the pipeline, starting from iClone 8 onwards. For the full pipeline including CC5 preparation, see `PIPELINE_PLAN.md`.

---

## Overview

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         iCLONE AUTOMATION SCOPE                             │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─────────────┐     ┌─────────────────────────────────────────────────┐    │
│  │   iClone    │     │              Python Plugin                      │    │
│  │   Scene     │────>│                                                 │    │
│  │             │     │  1. Read manifest                               │    │
│  │ Contains:   │     │  2. For each character × platform:              │    │
│  │ - Avatars   │     │     a. Configure visibility                     │    │
│  │ - Props     │     │     b. Load/attach props                        │    │
│  │ - Morphs    │     │     c. Set morph weights                        │    │
│  │             │     │     d. Export FBX/GLB                           │    │
│  └─────────────┘     │     e. Restore scene state                      │    │
│                      │  3. Publish to git                              │    │
│                      │                                                 │    │
│                      └──────────────────────┬──────────────────────────┘    │
│                                             │                               │
│                                             ▼                               │
│                      ┌─────────────────────────────────────────────────┐    │
│                      │              Git Repository                     │    │
│                      │  - characters/{name}/{variant}/{name}.fbx       │    │
│                      │  - manifest.json                                │    │
│                      └─────────────────────────────────────────────────┘    │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Prerequisites (Input State)

Before automation begins, the iClone scene must contain:

| Asset Type | Naming Convention | Example |
|------------|-------------------|---------|
| Base avatars (per bone count) | `{character}_{variant}` | `hero_desktop`, `hero_mobile` |
| Optional separate parts | `{character}_{part}` | `hero_head`, `hero_hands` |
| Platform-specific props | `{character}_{prop}` | `hero_cape`, `hero_hair_physics` |
| Shared props | `{prop_name}` | `sword`, `shield` |

**Scene Layout Example:**
```
iClone Scene
├── hero_desktop          (avatar, 101 bones)
├── hero_mobile           (avatar, 22 bones)
├── hero_cape             (prop, linked to hero_desktop)
├── hero_hair_physics     (prop, linked to hero_desktop)
├── hero_hair_simple      (prop, linked to hero_mobile)
└── villain_desktop       (avatar, 101 bones)
```

---

## Execution Flow

### Step 1: Plugin Initialization

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ TRIGGER: iClone launches OR user clicks menu item                           │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│ main.py::initialize_plugin()                                                │
│   │                                                                         │
│   ├─> Load export_manifest.json                                             │
│   │     - Staging directory path                                            │
│   │     - Git repository config                                             │
│   │     - Character definitions                                             │
│   │     - Platform export rules                                             │
│   │                                                                         │
│   ├─> Initialize BatchExporter                                              │
│   │     - Validate staging directory exists                                 │
│   │     - Load platform configurations                                      │
│   │                                                                         │
│   ├─> Initialize GitPublisher                                               │
│   │     - Validate git repo path                                            │
│   │     - Check git/LFS availability                                        │
│   │                                                                         │
│   └─> Register menu items                                                   │
│         - "Export & Publish to Git"                                         │
│         - "Export Only (No Git)"                                            │
│         - "Validate Scene"                                                  │
│         - "Export Selected Character"                                       │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

### Step 2: Scene Validation

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ TRIGGER: User clicks "Validate Scene" OR auto-runs before export           │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│ batch_exporter.py::validate_scene()                                         │
│   │                                                                         │
│   ├─> Scan scene for avatars                                                │
│   │     avatars = RLPy.RScene.GetAvatars(EAvatarType_Standard)              │
│   │                                                                         │
│   ├─> Scan scene for props                                                  │
│   │     props = RLPy.RScene.GetProps()                                      │
│   │                                                                         │
│   ├─> For each avatar, collect info:                                        │
│   │     - Name                                                              │
│   │     - Bone count (via GetSkeletonComponent().GetSkinBones())            │
│   │     - Mesh names (via GetMeshNames())                                   │
│   │     - Linked props                                                      │
│   │                                                                         │
│   ├─> Compare against manifest                                              │
│   │     - Report MISSING avatars (in manifest but not scene)                │
│   │     - Report EXTRA avatars (in scene but not manifest)                  │
│   │     - Report MISSING props (referenced but not found)                   │
│   │                                                                         │
│   └─> Output validation report                                              │
│         - Print to console                                                  │
│         - Return success/failure                                            │
│                                                                             │
│ FRAGILITY:                                                                  │
│   - Avatar names must EXACTLY match manifest                                │
│   - Prop names must EXACTLY match manifest                                  │
│   - Typos cause silent failures                                             │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

### Step 3: Export Loop (Per Character × Platform)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ TRIGGER: User clicks "Export & Publish to Git"                              │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│ batch_exporter.py::export_all()                                             │
│   │                                                                         │
│   └─> For each character_config in manifest.characters:                     │
│         │                                                                   │
│         └─> For each platform in character_config.platforms:                │
│               │                                                             │
│               │  ┌────────────────────────────────────────────────────────┐ │
│               │  │ STEP 3a: PREPARE SCENE STATE                          │ │
│               │  ├────────────────────────────────────────────────────────┤ │
│               │  │                                                        │ │
│               │  │ save_scene_state()                                     │ │
│               │  │   - Record current visibility of all objects           │ │
│               │  │   - Record current morph weights                       │ │
│               │  │   - Record linked props                                │ │
│               │  │                                                        │ │
│               │  └────────────────────────────────────────────────────────┘ │
│               │                            │                                │
│               │                            ▼                                │
│               │  ┌────────────────────────────────────────────────────────┐ │
│               │  │ STEP 3b: CONFIGURE VISIBILITY                         │ │
│               │  ├────────────────────────────────────────────────────────┤ │
│               │  │                                                        │ │
│               │  │ apply_visibility(character_config.visibility)          │ │
│               │  │                                                        │ │
│               │  │ For each object in visibility.hide:                    │ │
│               │  │   obj = RLPy.RScene.FindObject(name)                   │ │
│               │  │   obj.SetVisible(RLPy.RTime(0), False)                 │ │
│               │  │                                                        │ │
│               │  │ For each object in visibility.show:                    │ │
│               │  │   obj = RLPy.RScene.FindObject(name)                   │ │
│               │  │   obj.SetVisible(RLPy.RTime(0), True)                  │ │
│               │  │                                                        │ │
│               │  │ FRAGILITY:                                             │ │
│               │  │   - Object not found = silent skip or error?           │ │
│               │  │   - Visibility is time-based (frame 0)                 │ │
│               │  │                                                        │ │
│               │  └────────────────────────────────────────────────────────┘ │
│               │                            │                                │
│               │                            ▼                                │
│               │  ┌────────────────────────────────────────────────────────┐ │
│               │  │ STEP 3c: LOAD AND ATTACH PROPS                        │ │
│               │  ├────────────────────────────────────────────────────────┤ │
│               │  │                                                        │ │
│               │  │ apply_props(avatar, character_config.props)            │ │
│               │  │                                                        │ │
│               │  │ For each prop_config in props.add:                     │ │
│               │  │   # Load prop from file                                │ │
│               │  │   prop = RLPy.RFileIO.LoadObject(prop_config.path)     │ │
│               │  │                                                        │ │
│               │  │   # Attach to avatar at specified bone                 │ │
│               │  │   if prop_config.attach_to:                            │ │
│               │  │     bone = find_bone(avatar, prop_config.attach_to)    │ │
│               │  │     prop.LinkTo(bone, EAlignType_None, RTime(0))       │ │
│               │  │                                                        │ │
│               │  │ For each prop_name in props.remove:                    │ │
│               │  │   prop = RLPy.RScene.FindObject(prop_name)             │ │
│               │  │   prop.SetVisible(RLPy.RTime(0), False)                │ │
│               │  │   # OR: RLPy.RScene.RemoveObject(prop)                 │ │
│               │  │                                                        │ │
│               │  │ FRAGILITY:                                             │ │
│               │  │   - Prop file path must be valid                       │ │
│               │  │   - Bone name must exist on avatar                     │ │
│               │  │   - LoadObject adds to scene (must clean up)           │ │
│               │  │                                                        │ │
│               │  └────────────────────────────────────────────────────────┘ │
│               │                            │                                │
│               │                            ▼                                │
│               │  ┌────────────────────────────────────────────────────────┐ │
│               │  │ STEP 3d: SET MORPH WEIGHTS                            │ │
│               │  ├────────────────────────────────────────────────────────┤ │
│               │  │                                                        │ │
│               │  │ apply_morphs(avatar, character_config.morphs)          │ │
│               │  │                                                        │ │
│               │  │ morph_component = avatar.GetMorphComponent()           │ │
│               │  │                                                        │ │
│               │  │ For each mesh_name, morph_weights in morphs:           │ │
│               │  │   For each morph_name, weight in morph_weights:        │ │
│               │  │     morph_component.AddKey(                            │ │
│               │  │       mesh_name,                                       │ │
│               │  │       morph_name,                                      │ │
│               │  │       RLPy.RTime(0),                                   │ │
│               │  │       weight,      # 0.0 to 1.0                        │ │
│               │  │       False,       # bSendEvent                        │ │
│               │  │       False        # bPauseAP                          │ │
│               │  │     )                                                  │ │
│               │  │                                                        │ │
│               │  │ FRAGILITY:                                             │ │
│               │  │   - Mesh name must exist on avatar                     │ │
│               │  │   - Morph name must exist on mesh                      │ │
│               │  │   - Invalid names = silent failure                     │ │
│               │  │                                                        │ │
│               │  └────────────────────────────────────────────────────────┘ │
│               │                            │                                │
│               │                            ▼                                │
│               │  ┌────────────────────────────────────────────────────────┐ │
│               │  │ STEP 3e: EXPORT                                       │ │
│               │  ├────────────────────────────────────────────────────────┤ │
│               │  │                                                        │ │
│               │  │ export_avatar(avatar, platform_config)                 │ │
│               │  │                                                        │ │
│               │  │ # Build export path                                    │ │
│               │  │ output_path = f"{staging}/{platform}/{char}.{format}"  │ │
│               │  │                                                        │ │
│               │  │ # Get platform-specific export options                 │ │
│               │  │ options1 = platform_config.options1                    │ │
│               │  │ options1 |= EExportFbxOptions_RemoveHiddenMesh  # KEY! │ │
│               │  │                                                        │ │
│               │  │ # Execute export                                       │ │
│               │  │ if format == "fbx":                                    │ │
│               │  │   RLPy.RFileIO.ExportFbxFile(                          │ │
│               │  │     avatar,                                            │ │
│               │  │     output_path,                                       │ │
│               │  │     options1,                                          │ │
│               │  │     options2,                                          │ │
│               │  │     options3,                                          │ │
│               │  │     texture_size,                                      │ │
│               │  │     texture_format,                                    │ │
│               │  │     ""  # no animation                                 │ │
│               │  │   )                                                    │ │
│               │  │ elif format == "glb":                                  │ │
│               │  │   RLPy.RFileIO.ExportGlbFile(...)                      │ │
│               │  │                                                        │ │
│               │  │ # Record result                                        │ │
│               │  │ result = {                                             │ │
│               │  │   "status": "success" | "failed",                      │ │
│               │  │   "path": output_path,                                 │ │
│               │  │   "file_size": os.path.getsize(output_path),           │ │
│               │  │   "checksum": md5(output_path)                         │ │
│               │  │ }                                                      │ │
│               │  │                                                        │ │
│               │  │ FRAGILITY:                                             │ │
│               │  │   - Export can fail silently (returns status)          │ │
│               │  │   - Texture folder may not be created                  │ │
│               │  │   - GLB export is experimental API                     │ │
│               │  │                                                        │ │
│               │  └────────────────────────────────────────────────────────┘ │
│               │                            │                                │
│               │                            ▼                                │
│               │  ┌────────────────────────────────────────────────────────┐ │
│               │  │ STEP 3f: RESTORE SCENE STATE                          │ │
│               │  ├────────────────────────────────────────────────────────┤ │
│               │  │                                                        │ │
│               │  │ restore_scene_state(saved_state)                       │ │
│               │  │   - Restore visibility of all objects                  │ │
│               │  │   - Restore morph weights to original values           │ │
│               │  │   - Remove dynamically loaded props                    │ │
│               │  │                                                        │ │
│               │  │ WHY: Scene must be clean for next platform export      │ │
│               │  │                                                        │ │
│               │  │ FRAGILITY:                                             │ │
│               │  │   - If restore fails, subsequent exports corrupted     │ │
│               │  │   - Dynamically loaded props accumulate if not removed │ │
│               │  │                                                        │ │
│               │  └────────────────────────────────────────────────────────┘ │
│               │                                                             │
│               └─> Continue to next platform...                              │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

### Step 4: Git Publish

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ TRIGGER: All exports complete successfully                                  │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│ git_publisher.py::publish(export_results)                                   │
│   │                                                                         │
│   ├─> STEP 4a: PULL LATEST                                                  │
│   │     cd {repo_path}                                                      │
│   │     git pull origin main                                                │
│   │                                                                         │
│   │     ON FAILURE (merge conflict):                                        │
│   │       - Abort entire publish                                            │
│   │       - Print error message                                             │
│   │       - Exports remain in staging (not lost)                            │
│   │                                                                         │
│   ├─> STEP 4b: COPY FILES TO REPO                                           │
│   │     For each export_result:                                             │
│   │       source = staging/{platform}/{character}.fbx                       │
│   │       dest   = repo/characters/{character}/{variant}/{character}.fbx    │
│   │                                                                         │
│   │       # Copy FBX file                                                   │
│   │       shutil.copy2(source, dest)                                        │
│   │                                                                         │
│   │       # Copy texture folder if exists                                   │
│   │       if exists(source.fbm/):                                           │
│   │         shutil.copytree(source.fbm/, dest/textures/)                    │
│   │                                                                         │
│   ├─> STEP 4c: UPDATE MANIFEST                                              │
│   │     Load repo/manifest.json                                             │
│   │     For each exported character:                                        │
│   │       manifest.characters[name].variants[variant] = {                   │
│   │         path, checksum, timestamp, file_size                            │
│   │       }                                                                 │
│   │     Write repo/manifest.json                                            │
│   │                                                                         │
│   ├─> STEP 4d: STAGE FILES                                                  │
│   │     git add characters/{character}/                                     │
│   │     git add manifest.json                                               │
│   │                                                                         │
│   ├─> STEP 4e: COMMIT                                                       │
│   │     # Check if there are changes                                        │
│   │     git status --porcelain                                              │
│   │                                                                         │
│   │     IF no changes:                                                      │
│   │       Skip commit, print "No changes"                                   │
│   │                                                                         │
│   │     ELSE:                                                               │
│   │       git commit -m "chore(assets): update {characters}                 │
│   │                                                                         │
│   │       Variants updated:                                                 │
│   │       - hero/desktop (unity_desktop, unreal)                            │
│   │       - hero/mobile (unity_mobile, web)                                 │
│   │                                                                         │
│   │       Exported: {timestamp}"                                            │
│   │                                                                         │
│   └─> STEP 4f: PUSH                                                         │
│         git push origin main                                                │
│                                                                             │
│         ON FAILURE (rejected):                                              │
│           git pull --rebase origin main                                     │
│           git push origin main  # retry once                                │
│                                                                             │
│           IF still fails:                                                   │
│             Print error, commit saved locally                               │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Configuration Schema

### export_manifest.json (Full Schema)

```json
{
  "staging_dir": "D:/CharacterPipeline/Exports",

  "git": {
    "repo_path": "D:/CharacterAssets",
    "remote": "origin",
    "branch": "main",
    "auto_push": true
  },

  "props_library": {
    "base_path": "D:/CharacterPipeline/Props",
    "props": {
      "cape_physics": "accessories/cape_physics.iProp",
      "hair_physics": "hair/hair_physics.iProp",
      "hair_simple": "hair/hair_simple.iProp",
      "sword": "weapons/sword.iProp"
    }
  },

  "characters": {

    "hero_desktop": {
      "character_name": "hero",
      "description": "Desktop variant with physics accessories",
      "source_avatar": "hero_desktop",

      "platforms": ["unity_desktop", "unreal"],

      "visibility": {
        "show": ["hero_desktop", "hero_cape", "hero_hair_physics"],
        "hide": ["hero_mobile", "hero_hair_simple"]
      },

      "props": {
        "add": [
          {
            "prop_id": "cape_physics",
            "attach_to_bone": "CC_Base_Spine02",
            "position_offset": [0, 0, 0],
            "rotation_offset": [0, 0, 0]
          }
        ],
        "remove": []
      },

      "morphs": {
        "CC_Base_Body": {
          "Muscle_Definition": 0.8,
          "Body_Athletic": 0.5
        },
        "CC_Base_Head": {
          "Brow_Detail": 1.0,
          "Wrinkle_Forehead": 0.3
        }
      }
    },

    "hero_mobile": {
      "character_name": "hero",
      "description": "Mobile variant with simplified features",
      "source_avatar": "hero_mobile",

      "platforms": ["unity_mobile", "web"],

      "visibility": {
        "show": ["hero_mobile", "hero_hair_simple"],
        "hide": ["hero_desktop", "hero_cape", "hero_hair_physics"]
      },

      "props": {
        "add": [],
        "remove": ["hero_cape"]
      },

      "morphs": {
        "CC_Base_Head": {
          "Simplified_Face": 1.0,
          "Brow_Detail": 0.0,
          "Wrinkle_Forehead": 0.0
        }
      }
    },

    "hero_head_only": {
      "character_name": "hero_head",
      "description": "Head-only export for UI portraits",
      "source_avatar": "hero_desktop",

      "platforms": ["unity_desktop"],

      "visibility": {
        "show": ["hero_head"],
        "hide": ["hero_body", "hero_hands", "hero_cape", "hero_hair_physics"]
      },

      "props": {
        "add": [],
        "remove": []
      },

      "morphs": {}
    }
  },

  "platforms": {
    "unity_desktop": {
      "format": "fbx",
      "texture_size": 4096,
      "subfolder": "desktop",
      "export_options": {
        "remove_hidden_mesh": true,
        "remove_eyelash": false,
        "unity_preset": true
      }
    },
    "unity_mobile": {
      "format": "fbx",
      "texture_size": 1024,
      "subfolder": "mobile",
      "export_options": {
        "remove_hidden_mesh": true,
        "remove_eyelash": true,
        "unity_preset": true
      }
    },
    "unreal": {
      "format": "fbx",
      "texture_size": 4096,
      "subfolder": "unreal",
      "export_options": {
        "remove_hidden_mesh": true,
        "unreal_preset": true,
        "unreal_ik_bones": true
      }
    },
    "web": {
      "format": "glb",
      "texture_size": 1024,
      "subfolder": "web",
      "export_options": {
        "remove_hidden_mesh": true
      }
    }
  },

  "output_structure": {
    "pattern": "characters/{character_name}/{subfolder}/{character_name}.{format}",
    "textures": "characters/{character_name}/{subfolder}/textures/"
  }
}
```

---

## API Reference (Quick)

### Visibility Control

```python
# Find object by name
obj = RLPy.RScene.FindObject(RLPy.EObjectType_Prop, "prop_name")
obj = RLPy.RScene.FindObject(RLPy.EObjectType_Avatar, "avatar_name")

# Set visibility at frame 0
obj.SetVisible(RLPy.RTime(0), False)  # Hide
obj.SetVisible(RLPy.RTime(0), True)   # Show

# Scene-level hide/show
RLPy.RScene.Hide(obj)
RLPy.RScene.Show(obj)
```

### Prop Loading & Attachment

```python
# Load prop from file
prop = RLPy.RFileIO.LoadObject("path/to/prop.iProp")

# Find bone on avatar
skeleton = avatar.GetSkeletonComponent()
root_bone = skeleton.GetRootBone()
# Traverse to find specific bone...

# Attach prop to avatar/bone
prop.LinkTo(avatar, RLPy.EAlignType_None, RLPy.RTime(0))

# Remove from scene
RLPy.RScene.RemoveObject(prop)
```

### Morph Control

```python
# Get morph component
morph_comp = avatar.GetMorphComponent()

# List morphs for a mesh
morph_names = morph_comp.GetMorphNames("CC_Base_Head")

# Set morph weight
morph_comp.AddKey(
    "CC_Base_Head",      # mesh name
    "Brow_Detail",       # morph name
    RLPy.RTime(0),       # time
    0.75,                # weight (0.0 - 1.0)
    False,               # send event
    False                # pause AP
)

# Get current weight
result = morph_comp.GetWeight("CC_Base_Head", "Brow_Detail", RLPy.RTime(0), 0)
weight = result[1]

# Remove all keys for a morph
morph_comp.RemoveAllKeys("CC_Base_Head", "Brow_Detail")
```

### Export

```python
# FBX Export
options1 = (
    RLPy.EExportFbxOptions_RemoveHiddenMesh |
    RLPy.EExportFbxOptions_AutoSkinRigidMesh
)
options2 = RLPy.EExportFbxOptions2_UnityPreset

result = RLPy.RFileIO.ExportFbxFile(
    avatar,
    "output/path.fbx",
    options1,
    options2,
    RLPy.EExportFbxOptions3__None,
    RLPy.EExportTextureSize_4096,
    RLPy.EExportTextureFormat_Png,
    ""  # animation path
)

success = (result == RLPy.RStatus.Success)
```

---

## Error Handling Matrix

| Step | Error | Detection | Recovery |
|------|-------|-----------|----------|
| Validation | Avatar not found | `FindObject` returns None | Abort with list of missing |
| Validation | Prop not found | `FindObject` returns None | Warning, continue |
| Visibility | Object not found | `FindObject` returns None | Warning, skip object |
| Props | File not found | `LoadObject` returns None | Error, skip prop |
| Props | Bone not found | Traverse returns None | Error, skip attachment |
| Morphs | Mesh not found | `GetMorphNames` returns empty | Warning, skip mesh |
| Morphs | Morph not found | `AddKey` returns failure | Warning, skip morph |
| Export | Export fails | Return status != Success | Error, continue to next |
| Export | File not created | `os.path.exists` False | Error, mark failed |
| Git Pull | Merge conflict | Non-zero exit | Abort publish |
| Git Push | Rejected | Non-zero exit | Rebase and retry once |

---

## State Management

### Scene State Object

```python
class SceneState:
    """Captures scene state before modifications for restoration."""

    def __init__(self):
        self.object_visibility = {}   # {name: bool}
        self.morph_weights = {}       # {avatar: {mesh: {morph: weight}}}
        self.loaded_props = []        # [prop_object, ...]

    def capture(self, scene):
        """Capture current state of all objects."""
        for obj in get_all_objects(scene):
            self.object_visibility[obj.GetName()] = obj.IsVisible()

        for avatar in get_avatars(scene):
            self.morph_weights[avatar.GetName()] = capture_morphs(avatar)

    def restore(self, scene):
        """Restore scene to captured state."""
        # Restore visibility
        for name, visible in self.object_visibility.items():
            obj = find_object(scene, name)
            if obj:
                obj.SetVisible(RLPy.RTime(0), visible)

        # Restore morphs
        for avatar_name, meshes in self.morph_weights.items():
            avatar = find_avatar(scene, avatar_name)
            if avatar:
                restore_morphs(avatar, meshes)

        # Remove dynamically loaded props
        for prop in self.loaded_props:
            RLPy.RScene.RemoveObject(prop)
```

---

## Output Structure

### Staging Directory (Temporary)

```
staging_dir/
├── unity/
│   ├── desktop/
│   │   ├── hero.fbx
│   │   └── hero.fbm/
│   │       ├── diffuse.png
│   │       └── normal.png
│   └── mobile/
│       ├── hero.fbx
│       └── hero.fbm/
├── unreal/
│   └── hero.fbx
├── web/
│   └── hero.glb
└── export_results.json
```

### Git Repository (Permanent)

```
CharacterAssets/
├── .git/
├── .gitattributes
├── characters/
│   ├── hero/
│   │   ├── desktop/
│   │   │   ├── hero.fbx
│   │   │   └── textures/
│   │   ├── mobile/
│   │   │   ├── hero.fbx
│   │   │   └── textures/
│   │   ├── unreal/
│   │   │   └── hero.fbx
│   │   └── web/
│   │       └── hero.glb
│   └── villain/
│       └── ...
└── manifest.json
```

---

## Performance Considerations

| Operation | Estimated Time | Notes |
|-----------|---------------|-------|
| Scene validation | <1 sec | Fast API calls |
| Visibility changes | <1 sec | In-memory state |
| Prop loading | 2-5 sec each | Disk I/O |
| Morph application | <1 sec | In-memory |
| FBX export | 10-60 sec | Depends on complexity |
| GLB export | 10-60 sec | Experimental, may vary |
| Scene restore | <1 sec | In-memory state |
| Git operations | 5-30 sec | Network dependent |

**Total per character (3 platforms):** ~2-5 minutes

---

## Testing Checklist

Before production use, verify:

- [ ] Plugin loads without errors on iClone startup
- [ ] Menu items appear in Plugins menu
- [ ] Validate Scene correctly identifies avatars and props
- [ ] Visibility changes work (object hidden in viewport)
- [ ] Hidden objects excluded from export (check FBX in Unity)
- [ ] Prop loading works from configured paths
- [ ] Prop attachment to bones works
- [ ] Morph weights apply correctly (visible in viewport)
- [ ] Export produces valid FBX files
- [ ] Export produces valid GLB files (if using web platform)
- [ ] Scene restores correctly after export
- [ ] Multiple sequential exports don't accumulate props
- [ ] Git pull works from configured repo
- [ ] Git commit creates proper message
- [ ] Git push succeeds (test with small change first)
- [ ] LFS handles large FBX files correctly
