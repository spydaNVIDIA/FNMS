# Claim-by-claim source review

Review date: November 29, 2026. All **19 selected claims** were checked. **9 original
verdicts agree, 7 disagree, and 3 remain unresolved** under a current-citation
comparison.

The sample contains all nine unsupported instances and ten supported instances selected
with seed 42. Exactly ten eligible supported instances exist, so all ten appear in
shuffled order. Unreachable, unverified, and stale copies are excluded. Repeated model
families and observations from different genuine runs remain included.

The review asks whether the entire claim follows from the cited page. A true fact found
elsewhere cannot repair the selected citation. Rounded model sizes and article-date
counts are read at their published precision; exact dates require explicit support.
Access differences and uncertain wording remain visible.

Counts compare original labels with independently inspected current citations.
Negative-label disagreements are apparent false negatives; the original fetched context
and rejection reason are unavailable. Unresolved cases are not forced into a binary
score. These counts do not establish historical same-context model accuracy.

The original reports, claim text, evidence, and model verdicts are preserved. The
completed judgments are in [claim-audit.json](claim-audit.json); access details and
corroborating sources are in [the source-review
record](claim-source-review-2026-11-29.json). Null correctness fields below mean
reviewed but unresolved.

| # | Claim and original citation | Model label | Source-review result |
|---|---|---|---|
| 1 | [GR00T N1.7 release, backbone, and open-source description](https://raw.githubusercontent.com/NVIDIA/Isaac-GR00T/HEAD/README.md) | unsupported | Unresolved — source support: unresolved |
| 2 | [GR00T N1.5 purpose, inputs, and architecture](https://sourceforge.net/projects/nvidia-isaac-gr00t.mirror) | unsupported | Disagrees — source support: supported |
| 3 | [OpenVLA REST-serving script](https://github.com/ptrkdy/openvla) | unsupported | Disagrees — source support: supported |
| 4 | [Octo pretraining on 800k demonstrations](https://www.trossenrobotics.com/post/foundation-models-for-robot-manipulation-pi0-biact-octo) | unsupported | Agrees — source support: unsupported |
| 5 | [Public pi0_base checkpoint on Hugging Face](https://huggingface.co/docs/lerobot/en/pi0) | unsupported | Disagrees — source support: supported |
| 6 | [SmolVLA 450M parameter size](https://www.physicalaifield.com/blog/robot-foundation-models-explained) | unsupported | Unresolved — source support: unresolved |
| 7 | [LeRobot 58,000-dataset count](https://techtimes.com/articles/317129/20260525/open-source-robotics-ai-reaches-inflection-point-lerobot-hub-surpasses-58000-datasets-one-year.htm) | unsupported | Disagrees at the article’s rounded, dated precision |
| 8 | [Public OpenVLA 7B checkpoint on Hugging Face](https://raw.githubusercontent.com/openvla/openvla/HEAD/README.md) | unsupported | Disagrees — source support: supported |
| 9 | [Public GR00T N1 checkpoint on Hugging Face](https://www.techtimes.com/articles/317129/20260525/open-source-robotics-ai-reaches-inflection-point-lerobot-hub-surpasses-58000-datasets-in-one-year.htm) | unsupported | Disagrees — source support: supported |
| 10 | [OpenVLA evaluation documentation added August 14, 2024](https://github.com/EIT-Humanoid-Robotics-Lab/openvla) | supported | Agrees — source support: supported |
| 11 | [OFT released exactly March 3, 2025](https://github.com/openvla/openvla) | supported | Disagrees — source support: unsupported |
| 12 | [Octo-Base: 93M parameters and public checkpoint](https://robotics.growbotics.ai/projects/foundation-models/octo) | supported | Agrees — source support: supported |
| 13 | [SmolVLA pretraining: 10.6 million frames](https://voxel51.com/glossary/smolvla) | supported | Agrees — source support: supported |
| 14 | [OpenVLA: 7 billion parameters](https://openvla.github.io/) | supported | Agrees — source support: supported |
| 15 | [Octo-Small: 27M parameters and public checkpoint](https://robotics.growbotics.ai/projects/foundation-models/octo) | supported | Agrees — source support: supported |
| 16 | [SmolVLA: exactly 450,046,176 parameters](https://www.ay-robots.com/arena/smolvla) | supported | Agrees — source support: supported |
| 17 | [Octo shared infrastructure and robot-data coverage](https://www.trossenrobotics.com/post/foundation-models-for-robot-manipulation-pi0-biact-octo) | supported | Agrees — source support: supported |
| 18 | [ACT action chunking and imitation-learning capabilities](https://github.com/Argo-Robot/foundation_models) | supported | Agrees — source support: supported |
| 19 | [Pi-zero exceeds 3 billion parameters](https://claru.ai/glossary/foundation-model-robotics) | supported | Unresolved — source support: unresolved |

## 1. GR00T N1.7 release, backbone, and open-source description

**Claim:** NVIDIA released GR00T N1.7, a general‑availability open‑source vision‑language‑action model with a Cosmos‑Reason2‑2B (Qwen3‑VL) backbone.

Run: `5ccbeeab-a708-4ab6-8977-489efaf4e368` · Claim ID: `claim-isaac-gr00t-n1.7-backbone`.

[Original cited source](https://raw.githubusercontent.com/NVIDIA/Isaac-GR00T/HEAD/README.md). Original model label: **unsupported**.

**Review:** Correctness of the original label remains **unresolved**.

The README explicitly announces N1.7 general availability, calls it a VLA, and
identifies Cosmos-Reason2-2B/Qwen3-VL. The unresolved element is the blanket open-source
characterization: the source calls it an open model and separately specifies Apache 2.0
code and NVIDIA Open Model License weights. This establishes accessible artifacts under
distinct terms, not whether the whole model meets the intended open-source definition. A
negative verdict is defensible under a strict reading, but its correctness is not
certified without resolving that terminology.

**Access:** The exact raw HEAD URL missed the web cache; the same upstream README was
freshly retrieved successfully through the GitHub file API at default main.

Additional inspected references: [reference 1](https://github.com/NVIDIA/Isaac-GR00T/blob/main/README.md).

**Qualifications:** The HEAD citation is mutable; a current blob SHA is recorded, not a
historical fetched-page snapshot. No legal or formal open-source-definition
certification is made. The worker returned no reason for unsupported; the licensing
issue is a review qualification, not a claimed diagnosis of the worker.

## 2. GR00T N1.5 purpose, inputs, and architecture

**Claim:** NVIDIA Isaac GR00T N1.5 is an open-source foundation model engineered for
generalized humanoid robot reasoning and manipulation, accepting multimodal inputs such
as language and images and using a diffusion transformer architecture.

Run: `5ccbeeab-a708-4ab6-8977-489efaf4e368` · Claim ID: `claim-isaac-gr00t-n1-5-description`.

[Original cited source](https://sourceforge.net/projects/nvidia-isaac-gr00t.mirror). Original model label: **unsupported**.

**Review:** Disagrees with the original label. Current source support: **supported**.

The cited project description explicitly identifies N1.5 as an open-source foundation
model, states its humanoid reasoning/manipulation purpose, names language/image inputs,
and describes its diffusion-transformer architecture. Those sentences support every
submitted component relative to this citation, so unsupported disagrees with the
independently read source. This is citation entailment, not independent certification of
the model facts or license classification.

**Access:** The no-slash original URL was unavailable to the web tool; the same
SourceForge project page with a trailing slash opened successfully and its description
was also returned by the search index.

Additional inspected references: [reference 1](https://sourceforge.net/projects/nvidia-isaac-gr00t.mirror/).

**Qualifications:** SourceForge expressly identifies itself as an unaffiliated mirror.
The claim is compound; it is nevertheless supported by the cited description.

## 3. OpenVLA REST-serving script

**Claim:** The OpenVLA repository provides a lightweight script for serving OpenVLA
models over a REST API, enabling easy integration into existing robot control stacks.

Run: `5ccbeeab-a708-4ab6-8977-489efaf4e368` · Claim ID: `claim-openvla-restapi-2024-09-01`.

[Original cited source](https://github.com/ptrkdy/openvla). Original model label: **unsupported**.

**Review:** Disagrees with the original label. Current source support: **supported**.

The cited README deployment paragraph explicitly offers a lightweight REST-serving
script and describes integrating OpenVLA into existing robot-control stacks. It links
vla-scripts/deploy.py. The upstream README independently contains the same feature
description. The negative label therefore disagrees with current cited-page support.

**Access:** Freshly retrieved the README of the exact cited repository through the GitHub file API; upstream README was also read separately.

Additional inspected references: [reference
1](https://github.com/ptrkdy/openvla/blob/main/README.md), [reference
2](https://github.com/openvla/openvla/blob/main/README.md).

**Qualifications:** The citation is another account's copy rather than upstream. The
2024-09-01 suffix is only in the ID; the actual claim does not assert that date and this
paragraph does not establish it.

## 4. Octo pretraining on 800k demonstrations

**Claim:** Octo is a large, transformer‑based policy pretrained on 800k demonstrations from the Open X‑Embodiment dataset.

Run: `6ff05126-d32d-4e07-8f3e-c084a4b0b47f` · Claim ID: `claim1-2`.

[Original cited
source](https://www.trossenrobotics.com/post/foundation-models-for-robot-manipulation-pi0-biact-octo).
Original model label: **unsupported**.

**Review:** Agrees with the original label. Current source support: **unsupported**.

The cited Trossen article describes Octo and broad robot-data coverage but does not
state 800,000 demonstrations or establish the full architecture-and-data claim. The
official Octo project independently confirms the transformer policy and 800k episodes,
but a different source cannot repair the selected citation. The unsupported label is
correct relative to the cited page.

**Access:** Exact cited page accessible through web reader on 2026-11-29; reader may use indexed content.

Additional inspected references: [reference 1](https://octo-models.github.io/).

**Qualifications:** This judges citation support, not whether the underlying Octo training statistic is false.

## 5. Public pi0_base checkpoint on Hugging Face

**Claim:** The pi0_base checkpoint is publicly released on Hugging Face.

Run: `93c34902-b3ef-4fb4-964b-46db4075dbf5` · Claim ID: `claim-67a2c626e3b089c29be1657cbb09c199a902e82cd22531a52b50468982fdd9b9`.

[Original cited source](https://huggingface.co/docs/lerobot/en/pi0). Original model label: **unsupported**.

**Review:** Disagrees with the original label. Current source support: **supported**.

The cited Pi0 documentation names lerobot/pi0_base as a pretrained model path and links
that exact checkpoint. Its linked public Hugging Face model page is accessible. The
source therefore supports the whole availability claim.

**Access:** accessible

Additional inspected references: [reference 1](https://huggingface.co/lerobot/pi0_base).

**Qualifications:** Public availability does not imply any particular license or
unrestricted use. No model weights were downloaded. This is a comparison with currently
retrieved source content. The original worker page bytes and complete model input are
not archived here, so a current disagreement does not establish a same-context
historical model error.

## 6. SmolVLA 450M parameter size

**Claim:** SmolVLA 450M has 450 million parameters.

Run: `d7e6a1f8-606b-44d1-abc9-c0d0da0f8b3e` · Claim ID: `claim-7ca31fb9b2d6b3239d5b863507c5e7457084f1e71290ba24cb3f693e83c48e3c`.

[Original cited source](https://www.physicalaifield.com/blog/robot-foundation-models-explained). Original model label: **unsupported**.

**Review:** Correctness of the original label remains **unresolved**.

The cited article lists SmolVLA 450M in its model-name column, but does not
independently state a parameter count or expand M into million parameters. Reading that
name as a rounded parameter size is plausible. Official LeRobot documentation
corroborates the 450M size, but that different source cannot supply missing explicit
support at the cited URL. The source-only label therefore remains unresolved rather than
declaring the claim false.

**Access:** accessible

Additional inspected references: [reference 1](https://huggingface.co/docs/lerobot/en/smolvla).

**Qualifications:** The ambiguity concerns citation sufficiency, not evidence that the
model has a different size. This review does not require an exact tensor inventory. This
is a comparison with currently retrieved source content. The original worker page bytes
and complete model input are not archived here, so a current disagreement does not
establish a same-context historical model error.

## 7. LeRobot 58,000-dataset count

**Claim:** LeRobot platform hosts 58,000 datasets.

Run: `d7e6a1f8-606b-44d1-abc9-c0d0da0f8b3e` · Claim ID: `claim-da3bde78ebdaa3af14ec6e6322d365fd1d46cdf32708b1105a74250adccf4e09`.

[Original cited
source](https://techtimes.com/articles/317129/20260525/open-source-robotics-ai-reaches-inflection-point-lerobot-hub-surpasses-58000-datasets-one-year.htm).
Original model label: **unsupported**.

**Review:** Disagrees with the original label. Current source support: **supported**.

The article explicitly describes the 58,000 datasets on the platform while its lead
qualifies the count as more than 58,000. Taken as the article's rounded count at its May
25, 2026 publication date, the claim is supported. A claim of exactly 58,000, or an
assertion about the current live total, would not be established by this evidence.

**Access:** accessible

**Qualifications:** Support is limited to an approximate article-date count. A clearer
claim would retain about or more than and the article date. This is a comparison with
currently retrieved source content. The original worker page bytes and complete model
input are not archived here, so a current disagreement does not establish a same-context
historical model error.

## 8. Public OpenVLA 7B checkpoint on Hugging Face

**Claim:** The OpenVLA 7B model checkpoint is publicly released on HuggingFace.

Run: `f31c23b4-dcf5-4a9a-9cfb-c51bd54bc5a8` · Claim ID: `claim-aa788d364747fa0c5f606d9b4a351b4d9f0fb6e163ac64f35c1bcf981da9aa66`.

[Original cited source](https://raw.githubusercontent.com/openvla/openvla/HEAD/README.md). Original model label: **unsupported**.

**Review:** Disagrees with the original label. Current source support: **supported**.

The exact cited raw README responds successfully. Its Pretrained VLAs section states
that model checkpoints are available on Hugging Face and explicitly links openvla-7b.
This supports the named OpenVLA 7B checkpoint claim, rather than merely a different
OpenVLA variant.

**Access:** accessible

Additional inspected references: [reference 1](https://github.com/openvla/openvla/blob/main/README.md).

**Qualifications:** The HEAD README is mutable. No model weights were downloaded, and
checkpoint availability does not establish unrestricted licensing. This is a comparison
with currently retrieved source content. The original worker page bytes and complete
model input are not archived here, so a current disagreement does not establish a
same-context historical model error.

## 9. Public GR00T N1 checkpoint on Hugging Face

**Claim:** The GR00T N1 foundation model for humanoid robots has its checkpoint publicly released on the Hugging Face Hub.

Run: `f31c23b4-dcf5-4a9a-9cfb-c51bd54bc5a8` · Claim ID: `claim-b4a33f77fd5272563b9716d87637287a9461f44dd6a8757f88efa584ae054b98`.

[Original cited
source](https://www.techtimes.com/articles/317129/20260525/open-source-robotics-ai-reaches-inflection-point-lerobot-hub-surpasses-58000-datasets-in-one-year.htm).
Original model label: **unsupported**.

**Review:** Disagrees with the original label. Current source support: **supported**.

The cited URL containing datasets-in-one-year redirects to the same canonical article
reached by row 7. It is not a missing article. The article explicitly identifies GR00T
N1 as a humanoid foundation model and states that NVIDIA released it on the Hugging Face
Hub in March 2025, supporting the claim at the news-report level.

**Access:** accessible

**Qualifications:** This is secondary-source support for a release. It is not a
checkpoint download test or a claim about a particular license. This is a comparison
with currently retrieved source content. The original worker page bytes and complete
model input are not archived here, so a current disagreement does not establish a
same-context historical model error.

## 10. OpenVLA evaluation documentation added August 14, 2024

**Claim:** On 2024-08-14 OpenVLA added a new "Evaluating OpenVLA" section with instructions for running BridgeData V2 WidowX robot evaluations.

Run: `5ccbeeab-a708-4ab6-8977-489efaf4e368` · Claim ID: `claim-openvla-bridge-2024-08-14`.

[Original cited source](https://github.com/EIT-Humanoid-Robotics-Lab/openvla). Original model label: **supported**.

**Review:** Agrees with the original label. Current source support: **supported**.

The dated changelog explicitly says this section was added on the specified date and
names the BridgeData V2 WidowX evaluations. The claim describes that documentation event
faithfully. Unlike row 11, it does not convert a vague recently-released statement into
an exact release date.

**Access:** Freshly retrieved the README of the exact cited repository through GitHub;
the current upstream README was separately available for corroboration.

Additional inspected references: [reference
1](https://github.com/EIT-Humanoid-Robotics-Lab/openvla/blob/main/README.md), [reference
2](https://github.com/openvla/openvla/blob/main/README.md).

**Qualifications:** This is a copied repository, although its event description also
appears upstream. It establishes an older documentation addition, not a recent model
release. The review compares source meaning; it does not independently reconstruct the
actual repository change at that historical date.

## 11. OFT released exactly March 3, 2025

**Claim:** On 2025-03-03 OpenVLA released the Optimized Fine-Tuning (OFT) recipe,
achieving 25–50× faster inference speed and higher task success rates compared to
vanilla fine-tuning.

Run: `5ccbeeab-a708-4ab6-8977-489efaf4e368` · Claim ID: `claim-openvla-oft-2025-03-03`.

[Original cited source](https://github.com/openvla/openvla). Original model label: **supported**.

**Review:** Disagrees with the original label. Current source support: **unsupported**.

The March 3 changelog entry says OFT was recently released and gives the claimed
comparative inference-speed range and higher success rates. The date labels the update,
not explicitly the release event. The full claim asserts that release occurred on March
3, which is not established by this passage. Under whole-claim support the positive
verdict is wrong, even though the excerpt is present and the performance portion is
supported.

**Access:** Freshly retrieved the exact cited upstream repository README through GitHub.

Additional inspected references: [reference 1](https://github.com/openvla/openvla/blob/main/README.md).

**Qualifications:** Unsupported exact precision is not proof that the actual release
date was different; no alternate date is asserted. This is a semantic support failure;
passing a substring check does not establish the whole claim. The benchmark range is the
project's report, not a performance measurement made during this review.

## 12. Octo-Base: 93M parameters and public checkpoint

**Claim:** Octo-Base checkpoint has 93 million parameters and is publicly released on Hugging Face.

Run: `93c34902-b3ef-4fb4-964b-46db4075dbf5` · Claim ID: `claim-9fde841879a486eb5c9a3613a3a7d6c13c22dd1910a9eb32e5b8c7ea840f2115`.

[Original cited source](https://robotics.growbotics.ai/projects/foundation-models/octo). Original model label: **supported**.

**Review:** Agrees with the original label. Current source support: **supported**.

The exact citation explicitly identifies Octo-Base as the 93M checkpoint and says both
pretrained checkpoints can be downloaded from Hugging Face. This supports both parts of
the claim, rather than merely mentioning the model. The official Octo repository and
public Octo-Base 1.5 model card independently corroborate the size and release.

**Access:** Exact cited URL returned HTTP 200; web-reader text and direct HTTP access both inspected.

Additional inspected references: [reference 1](https://github.com/octo-models/octo),
[reference 2](https://huggingface.co/rail-berkeley/octo-base-1.5).

**Qualifications:** 93 million is the published rounded model size. Public model-card
availability was checked; checkpoint weight files were not downloaded.

## 13. SmolVLA pretraining: 10.6 million frames

**Claim:** SmolVLA was pretrained on 10.6 million frames.

Run: `f31c23b4-dcf5-4a9a-9cfb-c51bd54bc5a8` · Claim ID: `claim-361f195978063939fb8d7db1ccf59fafadbebbe656e83e8bd11f6662fbca4675`.

[Original cited source](https://voxel51.com/glossary/smolvla). Original model label: **supported**.

**Review:** Agrees with the original label. Current source support: **supported**.

The cited glossary explicitly attributes a 10.6-million-frame pretraining dataset to
SmolVLA. The original SmolVLA paper corroborates this in Section 3.2, Table 1, whose
frame-count column is 10.6M. The claim preserves the frame unit and does not confuse it
with the separate episode count.

**Access:** Exact cited URL returned HTTP 200; relevant pretraining paragraph and question/answer text inspected.

Additional inspected references: [reference 1](https://arxiv.org/html/2506.01844v1).

**Qualifications:** The count describes the published base-model pretraining dataset; it is not a claim about later fine-tuning datasets.

## 14. OpenVLA: 7 billion parameters

**Claim:** OpenVLA has 7 billion parameters.

Run: `d7e6a1f8-606b-44d1-abc9-c0d0da0f8b3e` · Claim ID: `claim-f193bb4bb6b1ba3778a10e836869273b9fce8ea4e13227728ebbaa3bd76b9df3`.

[Original cited source](https://openvla.github.io/). Original model label: **supported**.

**Review:** Agrees with the original label. Current source support: **supported**.

The official project introduction describes OpenVLA as a 7B-parameter model. The source
directly supports the parameter-scale claim without requiring an inference from training
data or an unrelated architecture description.

**Access:** Exact cited official project URL returned HTTP 200; introduction inspected.

**Qualifications:** 7B is the published rounded size designation, not an exact tensor-by-tensor parameter total.

## 15. Octo-Small: 27M parameters and public checkpoint

**Claim:** Octo-Small checkpoint has 27 million parameters and is publicly released on Hugging Face.

Run: `93c34902-b3ef-4fb4-964b-46db4075dbf5` · Claim ID: `claim-d8716d6dc1c5c90e5666706f791dd4eacf884544a91b2ab7e8a3764f76b0453c`.

[Original cited source](https://robotics.growbotics.ai/projects/foundation-models/octo). Original model label: **supported**.

**Review:** Agrees with the original label. Current source support: **supported**.

The exact citation identifies Octo-Small as the 27M checkpoint and explicitly states
that both listed checkpoints are downloadable from Hugging Face. The official repository
and public Octo-Small 1.5 model card corroborate the parameter count and availability.
This is a distinct checkpoint-size claim, even though it shares a source with row 12.

**Access:** Exact cited URL returned HTTP 200; same source as row 12, reviewed for the distinct Small checkpoint.

Additional inspected references: [reference 1](https://github.com/octo-models/octo),
[reference 2](https://huggingface.co/rail-berkeley/octo-small-1.5).

**Qualifications:** 27 million is the published rounded model size. The shared source
does not provide an independent second evaluation of the broader Octo model family.

## 16. SmolVLA: exactly 450,046,176 parameters

**Claim:** SmolVLA has 450,046,176 parameters.

Run: `f31c23b4-dcf5-4a9a-9cfb-c51bd54bc5a8` · Claim ID: `claim-08717fdfe100e6475ab94d3260fab83e4fcc269f076610bdcc3815f520fc887b`.

[Original cited source](https://www.ay-robots.com/arena/smolvla). Original model label: **supported**.

**Review:** Agrees with the original label. Current source support: **supported**.

The exact citation states the full 450,046,176 count and attributes it to the base
checkpoint safetensors index. The primary Hugging Face model API independently reports
total=450046176, comprising 446772624 BF16 and 3273552 F32 parameters; those counts sum
to the claimed total. This verifies the precise count, rather than relying on the
rounded 450M label.

**Access:** The web reader could not retrieve this URL, but direct HTTPS access to the
exact citation returned HTTP 200 and its rendered text was inspected.

Additional inspected references: [reference
1](https://huggingface.co/lerobot/smolvla_base), [reference
2](https://huggingface.co/api/models/lerobot/smolvla_base).

**Qualifications:** The exact number applies to lerobot/smolvla_base as indexed by
Hugging Face; differently configured or fine-tuned variants need their own count. The
independent primary source corroborates, rather than replaces, the original citation.

## 17. Octo shared infrastructure and robot-data coverage

**Claim:** Open-source generalist models such as OCTO emphasize shared research infrastructure and broader robot-data coverage.

Run: `6ff05126-d32d-4e07-8f3e-c084a4b0b47f` · Claim ID: `claim1-1`.

[Original cited
source](https://www.trossenrobotics.com/post/foundation-models-for-robot-manipulation-pi0-biact-octo).
Original model label: **supported**.

**Review:** Agrees with the original label. Current source support: **supported**.

The cited article explicitly describes open generalist models including Octo as sharing
research infrastructure and expanding robot-data coverage. Both parts of this narrow
qualitative claim are present.

**Access:** Exact cited page accessible through web reader on 2026-11-29; reader may use indexed content.

**Qualifications:** This is a qualitative source-supported description, not a new release or a measurement of coverage.

## 18. ACT action chunking and imitation-learning capabilities

**Claim:** ACT leverages transformer-based action chunking and end-to-end imitation
learning to enable low-cost robotic arms to perform complex tasks with high success
rates.

Run: `6ff05126-d32d-4e07-8f3e-c084a4b0b47f` · Claim ID: `claim2-1`.

[Original cited source](https://github.com/Argo-Robot/foundation_models). Original model label: **supported**.

**Review:** Agrees with the original label. Current source support: **supported**.

The cited repository description explicitly associates ACT with transformer action
chunks, end-to-end imitation learning, inexpensive robotic arms, and strong task
success. The following paragraph reports 80–90% success on fine manipulation tasks. The
supported label fits the claim; whether ACT belongs in a foundation-model ranking is a
separate selection question.

**Access:** Exact cited page accessible through web reader on 2026-11-29; reader may use indexed content.

**Qualifications:** The broad success description is source-reported and task-dependent, not an independently replicated benchmark.

## 19. Pi-zero exceeds 3 billion parameters

**Claim:** pi-zero has more than 3 billion parameters.

Run: `d7e6a1f8-606b-44d1-abc9-c0d0da0f8b3e` · Claim ID: `claim-20113bbd2073bd18b3b36492f1cd4af04b3e102495c31da2d419b038d9e55245`.

[Original cited source](https://claru.ai/glossary/foundation-model-robotics). Original model label: **supported**.

**Review:** Correctness of the original label remains **unresolved**.

The current cited page says pi-zero reportedly exceeds 3B parameters, matching the
recorded evidence phrase. The claim removes reportedly. Its numerical threshold is
reported by the source, but its stronger unqualified form is not conclusively supported.
The original supported label therefore remains unresolved under whole-claim review.

**Access:** accessible

**Qualifications:** This does not show that the parameter threshold is false. Separate
primary evidence could resolve the model-size fact, but would not change what this cited
page actually qualifies. This is a comparison with currently retrieved source content.
The original worker page bytes and complete model input are not archived here, so a
current disagreement does not establish a same-context historical model error.
