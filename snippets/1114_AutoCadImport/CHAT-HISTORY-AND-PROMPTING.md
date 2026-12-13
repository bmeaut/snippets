# Project Chat History and Prompting Retrospective

## 1. Purpose of this document

This document records the major decisions and lessons from the AutoCadAI development conversation. It is a project summary, not a verbatim transcript. The ratings are practical estimates intended to improve future prompts and collaboration.

## 2. Rating scale

Each prompt is rated from 1 to 5:

- **Clarity**: How clearly the request described the desired outcome.
- **Context**: How much relevant technical information was provided.
- **Actionability**: How directly the request could be converted into implementation or a test.

The ratings are not a judgment of the user. Early exploratory prompts are valuable even when they intentionally leave details open.

## 3. Conversation history

### 3.1 Product direction and technology selection

**Request:** Build an application that can read AutoCAD drawings, display DXF files, and eventually answer questions such as the glass area of a building.

**Result:** The project direction was established as a Windows desktop application with DXF viewing, deterministic geometry analysis, and a later AI question-answering layer.

**Ratings:** Clarity 4/5, Context 4/5, Actionability 3/5.

**What worked well:**

- Clearly described the long-term user goal.
- Included a concrete example question.
- Identified DXF and layer-based analysis as important.

**What would improve the prompt:**

- State the target operating system, expected file sizes, offline/online requirements, and whether source drawings may contain sensitive data.
- Separate the minimum viable viewer from later AI and measurement features.

### 3.2 Performance and language comparison

**Request:** Consider whether C# or C++ would be better for files up to approximately 1.5 million lines, and ask how modern the frontend could look.

**Result:** The project moved toward C#/.NET and WinUI 3 for the Windows desktop UI, while keeping performance and a modern interface as design goals.

**Ratings:** Clarity 5/5, Context 4/5, Actionability 4/5.

**What worked well:**

- Included a measurable file-size concern.
- Explicitly challenged the initial technology recommendation.
- Connected backend performance with frontend quality.

**What would improve the prompt:**

- Include a target load time, acceptable interaction latency, and expected hardware.
- Clarify whether cross-platform support is required before choosing a Windows-specific UI framework.

### 3.3 Project creation

**Request:** Explain how to start the first Visual Studio project.

**Result:** A packaged WinUI 3 desktop application targeting .NET 8 and x64 was created.

**Ratings:** Clarity 5/5, Context 3/5, Actionability 5/5.

**What worked well:**

- Asked for a concrete next step.
- Allowed the implementation to establish a working project baseline.

**What would improve the prompt:**

- State the installed Visual Studio version and workloads.
- State whether the project should be packaged, unpackaged, or prepared for Store distribution.

### 3.4 Initial DXF loading and UI

**Request:** Add DXF loading, a viewer, layer information, and a modern CAD-style layout.

**Result:** Async loading, progress reporting, error handling, layer listing, bounds, entity counts, and a three-panel UI were added.

**Ratings:** Clarity 4/5, Context 4/5, Actionability 4/5.

**What worked well:**

- Identified the first usable application workflow.
- Focused on loading and UI before AI features.

**What would improve the prompt:**

- Define which entity types must be supported in the first version.
- Provide one representative DXF file and expected visual behavior for it.

### 3.5 Rendering corrections

**Requests:** Add rendering; fix triangles, missing objects, labels, repeated shapes, misplaced geometry, and lag.

**Result:** The renderer evolved from a custom C# parser toward a hybrid Python/`ezdxf` pipeline. Unsafe HATCH and SPLINE approximations were disabled or corrected, named block inserts were expanded, and Win2D geometry caching was added.

**Ratings:** Clarity 3/5 for individual visual reports, Context 4/5 when screenshots were supplied, Actionability 3/5.

**What worked well:**

- Visual screenshots made the rendering problems concrete.
- Repeatedly reported the observed behavior instead of prescribing a potentially incorrect fix.
- Highlighted both correctness and performance.

**What would improve the prompt:**

- Include the exact file used, entity type if known, and whether the problem occurs at every zoom level.
- State whether the expected result is “hide the object,” “move it,” or “render it accurately.”
- For UI toggles, report the exact sequence: initial state, click action, expected change, actual change.

### 3.6 Architecture change to Python and `ezdxf`

**Request:** Consider external libraries or switching to Python because shapes remained inaccurate and loading was slow.

**Result:** A hybrid architecture was selected:

```text
WinUI 3 / C# -> Python worker -> ezdxf -> normalized JSON -> Win2D
```

**Ratings:** Clarity 5/5, Context 5/5, Actionability 5/5.

**What worked well:**

- Explicitly allowed a change in implementation direction.
- Connected accuracy, performance, and available libraries.
- Preserved the existing UI while changing the DXF interpretation layer.

**What would improve the prompt:**

- State whether Python may be a required installation or must be bundled for end users.
- Identify whether the application must work offline.
- Define whether licensing constraints apply to `ezdxf` and future AI libraries.

### 3.7 Annotation filtering and fixture creation

**Requests:** Hide detached measurement/construction marks, then create a smaller DXF containing the relevant shapes for testing.

**Result:** Annotation-layer filtering was added, followed by a compact reproducible DXF fixture. The fixture was later expanded into a clearer 2D house plan with real dimension entities.

**Ratings:** Clarity 5/5, Context 4/5, Actionability 5/5.

**What worked well:**

- Asked for a reproducible test case rather than continuing to debug only a large production drawing.
- Focused on a small fixture containing known entity types.

**What would improve the prompt:**

- List the exact expected entities and their approximate positions.
- State which layers should be visible by default.
- Include a screenshot or simple sketch with expected dimensions.

### 3.8 Annotation toggle report

**Request:** The Show annotations checkbox did nothing.

**Result:** The issue was traced to cached Win2D geometry not being invalidated when the checkbox changed. The cache is now cleared and rebuilt.

**Ratings:** Clarity 5/5, Context 5/5, Actionability 5/5.

**What worked well:**

- Described the exact control and observed behavior.
- Supplied a screenshot.
- Allowed the implementation to inspect the event and rendering path.

**What would improve the prompt:**

- Also state whether **Show labels** was enabled.
- Mention which file was loaded and whether the application had been rebuilt after code changes.

## 4. Prompting guidelines for future work

### Strong bug-report template

```text
File:
Entity/layer involved:
Steps to reproduce:
Expected behavior:
Actual behavior:
Screenshot or sample file:
Does it happen at all zoom levels?:
Was the app rebuilt after the last change?:
```

### Strong feature-request template

```text
Feature:
User goal:
Required inputs:
Expected output:
Default behavior:
Performance requirement:
Example drawing or test case:
Out of scope:
```

### Strong performance-report template

```text
File size:
Entity count:
Machine specifications:
Time to load:
When lag occurs:
Whether zoom/pan or initial loading is affected:
Expected maximum latency:
```

## 5. General lessons

1. Use a small reproducible DXF before debugging a large architectural drawing.
2. Distinguish model geometry, annotation geometry, and labels in the data model.
3. Do not infer correctness from entity counts alone; verify positions and transformations.
4. Cache geometry only when every setting that affects the cache invalidates it.
5. Keep numeric CAD answers deterministic and use AI for explanation and natural-language interaction.
6. Report the exact expected behavior for toggles and filters.
7. Treat screenshots as evidence of a rendering symptom, not as a complete specification.
8. When changing architecture, preserve a known-good fixture and validation command.

## 6. Current improvement priorities

- Replace annotation-name heuristics with explicit layer visibility controls.
- Add automated fixture assertions for dimension values and segment counts.
- Test dimensions using several dimension styles and orientations.
- Add a visual regression process for the house fixture.
- Document Python packaging for end-user distribution.
- Define the contract for AI answers, including units, source layers, and uncertainty.

