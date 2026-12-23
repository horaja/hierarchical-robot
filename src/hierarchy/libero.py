"""A LIBERO task that also reports the full simulator state at every step.

Loading a saved state back into MuJoCo recreates the scene, so any step of a
recorded episode can be inspected or rendered again later.
"""

from lerobot.sim.integrations.libero import LiberoEnv


class Libero(LiberoEnv):
    def reset(self, **kwargs):
        observation, info = super().reset(**kwargs)
        return observation, info | {"state": self._env.get_sim_state()}

    def step(self, action):
        observation, reward, terminated, truncated, info = super().step(action)
        info["state"] = self._env.get_sim_state()
        return observation, reward, terminated, truncated, info
