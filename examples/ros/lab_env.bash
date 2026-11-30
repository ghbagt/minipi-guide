# 在已确认可写的课程目录内，使用 source 加载。本文件供 Bash 使用。
if [ -z "${LAB:-}" ] || [ ! -d "$LAB" ] || [ ! -w "$LAB" ]; then
    echo '请先把 LAB 设置为自己的可写课程目录，并核对 pwd。' >&2
    return 1
fi
if [ "${ROS_VERSION:-}" = 2 ]; then
    echo '当前是 ROS 2 环境，请在干净的 Bash 中载入 Noetic。' >&2
    return 1
fi
export ROS_HOME="$LAB/ros-home"
export ROS_LOG_DIR="$ROS_HOME/log"
export PYTHONDONTWRITEBYTECODE=1
mkdir -p -- "$ROS_LOG_DIR" || return 1
source /opt/ros/noetic/setup.bash || return 1
unset ROS_IP ROS_NAMESPACE
export ROS_HOSTNAME=127.0.0.1
export ROS_MASTER_URI="http://127.0.0.1:${MINIPI_LAB_PORT:-11371}"
