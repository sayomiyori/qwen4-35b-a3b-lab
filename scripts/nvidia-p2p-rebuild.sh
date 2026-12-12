#!/usr/bin/env bash
# Rebuild / verify permanent bare-metal PCIe BAR1 P2P DKMS stack after an NVIDIA
# driver or kernel update on Ubuntu (3x RTX 3090 sm_86, ReBAR 32G, no NVLink).
#
# Usage:
#   sudo bash scripts/nvidia-p2p-rebuild.sh --check [--verify-dma]
#   sudo bash scripts/nvidia-p2p-rebuild.sh                  # auto-detect driver version
#   sudo bash scripts/nvidia-p2p-rebuild.sh 580.196.07       # explicit driver tag
#   sudo bash scripts/nvidia-p2p-rebuild.sh --reload         # rebuild + swap live modules if GPUs are idle
set -euo pipefail

PATCH_URL_DEFAULT="https://github.com/NVIDIA/open-gpu-kernel-modules/compare/580.105.08...aikitoria:open-gpu-kernel-modules:580.105.08-p2p.patch"
PATCH_URL="${P2P_PATCH_URL:-$PATCH_URL_DEFAULT}"
ACS_PORTS=("0000:80:01.1" "0000:80:03.1" "0000:c0:01.1")
OWNER_VERIFY="${OWNER_VERIFY_BIN:-/usr/local/bin/owner_verify}"
[ -x "$OWNER_VERIFY" ] || OWNER_VERIFY="/home/${SUDO_USER:-${USER:-root}}/p2p-q35-lab/owner_verify"

MODE="build"
DRIVER_VER=""
RELOAD=0
VERIFY_DMA=0

for arg in "$@"; do
  case "$arg" in
    --check) MODE="check" ;;
    --verify-dma) VERIFY_DMA=1 ;;
    --reload) RELOAD=1 ;;
    -h|--help)
      sed -n '2,12p' "$0"
      exit 0
      ;;
    *) DRIVER_VER="$arg" ;;
  esac
done

check_health() {
  echo "=== BAR1 P2P Health Check ==="
  echo "[1] DKMS status:"
  dkms status | grep -E 'gpu-unlock|nvidia-open-p2p' || { echo "MISSING DKMS modules"; return 1; }

  echo "[2] Kernel module vs userland NVML version:"
  local mod_ver smi_ver
  mod_ver=$(cat /sys/module/nvidia/version 2>/dev/null || echo "unloaded")
  smi_ver=$(nvidia-smi --query-gpu=driver_version --format=csv,noheader | head -1)
  echo "    kernel=/sys/module/nvidia/version=${mod_ver} | nvidia-smi=${smi_ver}"
  [ "$mod_ver" = "$smi_ver" ] || { echo "MISMATCH between kernel module and NVML!"; return 1; }

  echo "[3] Root-port PCIe ACS control registers (expected 0000):"
  for rp in "${ACS_PORTS[@]}"; do
    local val
    val=$(setpci -s "$rp" ECAP_ACS+0x6.w 2>/dev/null || echo "err")
    echo "    $rp -> $val"
    [ "$val" = "0000" ] || { echo "ACS still enabled on $rp!"; return 1; }
  done

  echo "[4] GPU IOMMU group types (identity live or iommu=pt configured):"
  local grub_pt=0
  grep -q 'iommu=pt' /etc/default/grub 2>/dev/null && grub_pt=1 || true
  for gpu in 0000:81:00.0 0000:82:00.0 0000:c1:00.0; do
    local gt
    gt=$(cat "/sys/bus/pci/devices/$gpu/iommu_group/type" 2>/dev/null || echo "unknown")
    if [ "$gt" = "identity" ]; then
      echo "    $gpu -> $gt (active)"
    elif [ "$grub_pt" -eq 1 ]; then
      echo "    $gpu -> $gt (iommu=pt configured in /etc/default/grub for next reboot)"
    else
      echo "    $gpu -> $gt (MISSING iommu=pt in /etc/default/grub!)"
      return 1
    fi
  done

  echo "[5] nvidia-smi topo -p2p r/w:"
  nvidia-smi topo -p2p r | grep -E 'GPU[0-9]'
  ! nvidia-smi topo -p2p r | grep -E '^ GPU[0-9]' | grep -qE 'CNS|NS|TNS' || { echo "P2P Read blocked!"; return 1; }
  ! nvidia-smi topo -p2p w | grep -E '^ GPU[0-9]' | grep -qE 'CNS|NS|TNS' || { echo "P2P Write blocked!"; return 1; }

  if [ "$VERIFY_DMA" -eq 1 ] && [ -x "$OWNER_VERIFY" ]; then
    echo "[6] Hardware DMA check ($OWNER_VERIFY --peer):"
    local dir rc=0
    dir="$(dirname "$OWNER_VERIFY")"
    for pair in '0 1' '1 0' '0 2' '2 0' '1 2' '2 1'; do
      (cd "$dir" && "$OWNER_VERIFY" --peer $pair) || rc=$?
    done
    [ "$rc" -eq 0 ] || return 1
  fi
  echo "BAR1 P2P HEALTH CHECK: OK"
}

if [ "$MODE" = "check" ]; then
  check_health
  exit 0
fi

if [ -z "$DRIVER_VER" ]; then
  DRIVER_VER=$(dpkg-query -W -f='${Version}\n' 'libnvidia-compute-*' 2>/dev/null | grep -oE '^[0-9]+\.[0-9]+\.[0-9]+' | sort -u | tail -1 || true)
  [ -n "$DRIVER_VER" ] || DRIVER_VER=$(nvidia-smi --query-gpu=driver_version --format=csv,noheader | head -1)
fi
[ -n "$DRIVER_VER" ] || { echo "Could not auto-detect NVIDIA driver version. Pass it explicitly."; exit 1; }

echo "=== Rebuilding nvidia-open-p2p DKMS for NVIDIA driver ${DRIVER_VER} ==="
WORK="/tmp/nvidia-open-p2p-rebuild-${DRIVER_VER}"
rm -rf "$WORK"
mkdir -p "$WORK"

PATCH_FILE="$WORK/bar1-p2p.patch"
curl -fsSL "$PATCH_URL" -o "$PATCH_FILE"

git clone --depth 1 --branch "$DRIVER_VER" https://github.com/NVIDIA/open-gpu-kernel-modules.git "$WORK/src"
cd "$WORK/src"
rm -f install.sh
if ! git apply --exclude=README.md --check "$PATCH_FILE"; then
  echo "ABORT: BAR1 P2P patch ($PATCH_URL) does NOT apply cleanly to tag $DRIVER_VER!"
  echo "Do not install unpatched modules. Update P2P_PATCH_URL to a matching branch patch and retry."
  exit 2
fi
git apply --exclude=README.md "$PATCH_FILE"

make -j"$(nproc)" KERNEL_UNAME="$(uname -r)" modules

DKMS_DIR="/usr/src/nvidia-open-p2p-${DRIVER_VER}"
sudo dkms remove -m nvidia-open-p2p -v "$DRIVER_VER" --all 2>/dev/null || true
sudo rm -rf "$DKMS_DIR"
sudo mkdir -p "$DKMS_DIR"
sudo cp -rL "$WORK/src/kernel-open/." "$DKMS_DIR/"
sudo make -C "$DKMS_DIR" clean

sudo tee "$DKMS_DIR/dkms.conf" >/dev/null <<EOF
PACKAGE_NAME="nvidia-open-p2p"
PACKAGE_VERSION="${DRIVER_VER}"
BUILT_MODULE_NAME[0]="nvidia"
BUILT_MODULE_NAME[1]="nvidia-uvm"
BUILT_MODULE_NAME[2]="nvidia-modeset"
BUILT_MODULE_NAME[3]="nvidia-drm"
BUILT_MODULE_NAME[4]="nvidia-peermem"
DEST_MODULE_LOCATION[0]="/updates/dkms"
DEST_MODULE_LOCATION[1]="/updates/dkms"
DEST_MODULE_LOCATION[2]="/updates/dkms"
DEST_MODULE_LOCATION[3]="/updates/dkms"
DEST_MODULE_LOCATION[4]="/updates/dkms"
MAKE[0]="'make' -j\$(nproc) KERNEL_UNAME=\${kernelver} modules"
CLEAN="'make' clean"
AUTOINSTALL="yes"
EOF

sudo dkms add -m nvidia-open-p2p -v "$DRIVER_VER"
for kdir in /lib/modules/*/build; do
  kver="$(basename "$(dirname "$kdir")")"
  echo "Building DKMS nvidia-open-p2p/${DRIVER_VER} for kernel ${kver}..."
  sudo dkms build -m nvidia-open-p2p -v "$DRIVER_VER" -k "$kver"
  sudo dkms install -m nvidia-open-p2p -v "$DRIVER_VER" -k "$kver" --force
done

sudo update-initramfs -u -k "$(uname -r)"
rm -rf "$WORK"

if [ "$RELOAD" -eq 1 ]; then
  echo "Reloading NVIDIA kernel modules..."
  sudo modprobe -r nvidia_uvm nvidia_drm nvidia_modeset nvidia_peermem nvidia
  sudo /usr/local/sbin/nvidia-p2p-acs-setup.sh
  sudo modprobe nvidia
  sudo modprobe nvidia_uvm
  sudo modprobe nvidia_modeset
  sudo modprobe nvidia_drm
  sudo nvidia-smi -pm 1
  check_health
else
  echo "DKMS build & install succeeded for nvidia-open-p2p/${DRIVER_VER}."
  echo "Reboot (or stop GPU workloads and run modprobe -r/modprobe) then run: $0 --check"
fi
