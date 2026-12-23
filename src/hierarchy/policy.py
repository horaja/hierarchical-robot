"""Any LeRobot vision-language-action policy behind one small interface."""

import numpy as np
import torch
from lerobot.configs import PreTrainedConfig
from lerobot.envs.configs import LiberoEnvConfig
from lerobot.envs.factory import make_env_pre_post_processors
from lerobot.envs.utils import prepare_canonical_observation
from lerobot.policies.factory import get_policy_class, make_pre_post_processors


class Policy:
    """Turns camera images and a command into robot actions.

    The model predicts a chunk of actions at a time and plays back `replan` of
    them, one per call, before it looks at the cameras again. `reset` drops
    whatever is left of the current chunk.
    """

    def __init__(self, checkpoint: str, replan: int = 10, device: str = "cuda"):
        config = PreTrainedConfig.from_pretrained(checkpoint)
        config.device = device
        config.n_action_steps = replan
        if hasattr(config, "compile_model"):
            config.compile_model = False  # compiling takes longer than most runs
        self.model = get_policy_class(config.type).from_pretrained(checkpoint, config=config)
        self.model.to(device).eval()

        # The simulator side adapts LIBERO to the policy's conventions; the
        # policy side normalizes, tokenizes and moves data to the device.
        self.from_simulator, self.to_simulator = make_env_pre_post_processors(
            LiberoEnvConfig(), config
        )
        self.encode, self.decode = make_pre_post_processors(
            config,
            pretrained_path=checkpoint,
            preprocessor_overrides={"device_processor": {"device": device}},
        )

    def reset(self) -> None:
        self.model.reset()
        self.encode.reset()
        self.decode.reset()

    @torch.inference_mode()
    def act(self, observation: dict[str, np.ndarray], commands: list[str]) -> np.ndarray:
        """Return the next action for each simulator in the batch."""
        batch = prepare_canonical_observation(observation) | {"task": commands}
        batch = self.encode(self.from_simulator(batch))
        action = self.decode(self.model.select_action(batch))
        return self.to_simulator({"action": action})["action"].cpu().numpy()
