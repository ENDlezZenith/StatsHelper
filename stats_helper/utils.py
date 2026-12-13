import json
import os
import re
from typing import Optional, Dict
from urllib.request import urlopen

from stats_helper import constants
from stats_helper.config import Config


def name_to_uuid_fromAPI(name):
	url = 'http://tools.glowingmines.eu/convertor/nick/' + name
	js = json.loads(urlopen(url).read().decode('utf8'))
	return js['offlinesplitteduuid']


def isBot(name: str):
	if len(name) < 4 or len(name) > 16:
		return True
	for bad_pattern in Config.get_instance().player_name_blacklist:
		if re.fullmatch(bad_pattern, name, re.IGNORECASE):
			return True
	return False


def get_stat_data(uuid: str, cls: str, target: str) -> Optional[int]:
	world_path = Config.get_instance().get_world_path()

	# 26.1+ 新路径：world/players/stats/<uuid>.json
	new_path = os.path.join(world_path, 'players', 'stats', uuid + '.json')
	# 26.1 之前旧路径：world/stats/<uuid>.json
	old_path = os.path.join(world_path, 'stats', uuid + '.json')

	# 优先读取新版本路径，不存在则回退到旧版本路径
	if os.path.exists(new_path):
		stats_path = new_path
	elif os.path.exists(old_path):
		stats_path = old_path
	else:
		return None

	try:
		with open(stats_path, 'r') as f:
			target_data: Dict[str, int] = json.load(f)['stats']['minecraft:' + cls]
			if target == constants.AllTargetTag:
				return sum(target_data.values())
			return target_data['minecraft:' + target]
	except:
		return None


def get_rank_color(rank: int) -> str:
	"""
	rank starts from 0
	"""
	return constants.rankColor[min(rank, len(constants.rankColor) - 1)]
