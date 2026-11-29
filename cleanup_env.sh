#!/bin/sh
# Прибирає середовище: зупиняє процеси в pc2 і видаляє простір імен
# (пара veth видаляється разом з ним). Запуск: sudo sh cleanup_env.sh
ip netns pids pc2 2>/dev/null | xargs -r kill
ip netns del pc2
