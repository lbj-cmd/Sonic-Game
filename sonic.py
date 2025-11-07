"""sonic class"""
from entity import Entity
from register import height
class Sonic(Entity):
    """init sonic"""
    def __init__(self, rect):
        Entity.__init__(self, rect)
        self.health = 3
        self.speed = (0,0)
        self.position = self.rect.topleft
        
        # AI系统所需属性
        self.velocity = (0, 0)  # 用于检测移动方向
        self.score = 0          # 用于动态难度调整
        self.kills = 0          # 用于动态难度调整
        self.deaths = 0         # 用于动态难度调整
        self.last_damaged = False  # 用于Q学习奖励计算

    def sonic_pos_restriction(self,zone):
        """restriction of sonic"""
        pos_x,pos_y = self.position
        idk = self.rect.size[1]
        if pos_y + idk > zone.bottom:
            pos_y = zone.bottom - idk
            self.speed = (0,0)
        if pos_y < zone.top:
            pos_y = zone.top
        self.position = (pos_x,pos_y)
        self.rect.topleft = self.position

    def on_floor(self):
        """check if sonic is on floor or not"""
        return self.position[1] == height - 200 - 144
    
    def update_velocity(self):
        """更新速度属性，用于AI学习"""
        self.velocity = self.speed
