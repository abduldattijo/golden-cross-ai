"""W&B integration (optional)."""
import logging

logger = logging.getLogger(__name__)

class WandbTracker:
    def __init__(self, project: str, enabled: bool = False):
        self.enabled = enabled
        if enabled:
            try:
                import wandb
                self.wandb = wandb
                self.run = wandb.init(project=project)
                logger.info("📊 W&B initialized")
            except ImportError:
                logger.warning("⚠️  wandb not installed, tracking disabled")
                self.enabled = False
        else:
            logger.info("📊 W&B tracking disabled (set enabled: true in config)")

    def log(self, metrics: dict):
        if self.enabled:
            self.wandb.log(metrics)

    def finish(self):
        if self.enabled:
            self.wandb.finish()
