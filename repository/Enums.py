from enum import Enum


class UserTagTask(Enum):
    UserLoss = "user_loss"
    UserVIP = "user_vip"
    UserHealth = "user_health"
    RiskUser = "risk_user"


UserTagThreshold = {
    UserTagTask.UserHealth: 0.5,
    UserTagTask.UserVIP: 0.584,
    UserTagTask.UserLoss: 0.8,
}

RiskUserTagThreshold = {
    UserTagTask.RiskUser: 0.6,
}
