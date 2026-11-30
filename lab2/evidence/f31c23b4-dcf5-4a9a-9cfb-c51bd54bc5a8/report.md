# Lab 2 robotics tracker

Run: f31c23b4-dcf5-4a9a-9cfb-c51bd54bc5a8
Status: partial
Research and verification results.

Worker researcher: step_budget_exhausted

## 1. OpenVLA (new)
OpenVLA has 7 billion parameters and its checkpoints are publicly released.
- [unreachable] OpenVLA has 7 billion parameters and its checkpoints are publicly released.
  Source: https://physicalailab.io/en/robot-foundation-model-guide

## 2. OpenVLA 7B checkpoint (new)
The OpenVLA 7B model checkpoint is publicly released on HuggingFace.
- [unsupported] The OpenVLA 7B model checkpoint is publicly released on HuggingFace.
  Source: https://raw.githubusercontent.com/openvla/openvla/HEAD/README.md

## 3. SmolVLA 450M parameters (new)
SmolVLA has 450,046,176 parameters.
- [supported] SmolVLA has 450,046,176 parameters.
  Source: https://www.ay-robots.com/arena/smolvla
  Evidence: The Hub safetensors index for lerobot/smolvla_base reports 450,046,176 parameters (446,772,624 in BF16 plus 3,273,552 in F32).

## 4. GR00T N1 checkpoint (new)
The GR00T N1 foundation model for humanoid robots has its checkpoint publicly released on the Hugging Face Hub.
- [unsupported] The GR00T N1 foundation model for humanoid robots has its checkpoint publicly released on the Hugging Face Hub.
  Source: https://www.techtimes.com/articles/317129/20260525/open-source-robotics-ai-reaches-inflection-point-lerobot-hub-surpasses-58000-datasets-in-one-year.htm

## 5. SmolVLA training frames (new)
SmolVLA was pretrained on 10.6 million frames.
- [supported] SmolVLA was pretrained on 10.6 million frames.
  Source: https://voxel51.com/glossary/smolvla
  Evidence: it was pretrained on 481 community datasets from the Hugging Face Hub, about 22,900 episodes and 10.6 million frames

Dropped: None
