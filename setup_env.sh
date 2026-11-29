#!/bin/sh
# Модель двох ПК на одному ноутбуці (як у ЛР6):
#   PC1 - основна система, enp3s0 = 10.0.0.1
#   PC2 - простір імен pc2, eth0 = 10.0.0.10, на ньому sshd та iperf3-сервер
# Запуск: sudo sh setup_env.sh
set -e

ip netns add pc2
ip link add enp3s0 type veth peer name eth0
ip link set eth0 netns pc2

ip addr add 10.0.0.1/24 dev enp3s0
ip link set enp3s0 up

ip netns exec pc2 ip link set lo up
ip netns exec pc2 ip addr add 10.0.0.10/24 dev eth0
ip netns exec pc2 ip link set eth0 up

# SSH-сервер всередині PC2 (мережа своя, файлова система та користувачі - спільні)
mkdir -p /run/sshd
ip netns exec pc2 /usr/sbin/sshd

ip -br addr show enp3s0
ip netns exec pc2 ip -br addr show eth0
