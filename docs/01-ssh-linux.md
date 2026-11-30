# 01　登录 Mini Pi，在自己的目录里练习 Linux

**适合谁**　刚拿到小派账号，第一次接触终端的同学。你会学会区分电脑和机器人，找到允许写入的位置，创建、修改和检索一份动作记录。最后将本仓库传到小派，供 Python 与 ROS 示例使用。

**需要什么**　一台已开机、运行 SSH 服务的小派，老师分配的账号、机器人在当前网络里的地址，以及一个允许你写入的目录。示例用 `nvidia@192.168.1.131` 和名为 `liwei` 的个人目录。上课时换成分配给你的账号、地址和目录。只在自己的目录做写入练习。

终端窗口出现 `PS C:\…>` 时，你在 Windows PowerShell。出现 `nvidia@主机名:~$` 时，通常已经登录机器人的 Bash。代码框不带提示符。**先看每一步的“输入位置”，每行输入后按 Enter。** 遇到 `read`、编辑器或确认提示时，先回答它，再输入下一条命令。

## 步骤 1　从电脑建立 SSH 会话

**原理**　SSH（Secure Shell）让本机把键盘输入送到远端、再把远端的屏幕输出显示回来。连接时，客户端与服务器协商加密参数并进行密钥交换。服务器用自己的主机密钥证明身份；你核对的“指纹”是这把公钥的摘要。随后轮到服务器验证登录者身份：密码登录通过加密连接验证口令，密钥登录由本机私钥完成签名，服务器用获准公钥检验签名。主机身份和登录账号身份是握手过程中的两个不同问题。

**输入位置**　Windows 搜索 PowerShell 并打开。已登录的同学可直接去步骤 2 核对身份。首次登录时输入：

```powershell
ssh -V
ssh nvidia@192.168.1.131
```

- `ssh -V` 显示本机 SSH 客户端版本，`V` 是大写。比如会看到含有 `OpenSSH` 的一行。
- `ssh 用户名@地址` 请求打开远程会话。示例里的 `nvidia` 是**小派上的账号**，`@` 右侧是**小派的地址**。未指定端口时使用 22，若老师给出特定端口，把 `-p 端口号` 放在目标之前。
- 第一次连接可能显示 `SHA256:...` 指纹。用老师通过已知渠道提供的指纹逐字核对，一致时输入 `yes` 并回车。客户端会在本机记录已确认的主机公钥，以便以后识别同一台机器。已有记录与现场指纹不同时，先核实设备身份和系统是否重新安装。
- 若提示输入密码，键入时屏幕通常没有星号，输完按 Enter。实验室已经配置密钥时，可能直接登录，也可能提示解锁本机私钥。

**运行通关结果**　窗口出现远端提示符，步骤 2 的 `whoami` 返回分配给你的账号。遇到 `Connection timed out`，对照实际地址和实验室网络；遇到 `Permission denied`，先核对账号和分配的登录方式。

**借助 AI 学习**

> 请用“我的笔记本连接教室里的一台机器人”为例，解释服务器主机指纹、用户公钥、用户私钥各属于谁。请给我一道判断题，等我回答再解释。不要让我提供密码或私钥。

## 步骤 2　辨认账号、机器和当前目录

**原理**　登录账号决定程序以谁的身份运行。Shell 还保存当前工作目录；使用相对路径时，Linux 从这个位置寻找文件。每个 SSH 窗口有自己的当前目录和变量。

**输入位置**　小派 SSH 窗口。逐行运行：

```bash
whoami
hostname
pwd
printf '%s\n' "$HOME"
cd /home
pwd
cd ~
pwd
```

| 指令 | 运行时发生什么 |
| --- | --- |
| `whoami` | 输出当前有效用户名，例如 `nvidia`。 |
| `hostname` | 输出这台 Linux 机器的主机名。记录真实值，稍后重连可对照。 |
| `pwd` | 打印当前工作目录的完整路径。 |
| `printf '%s\n' "$HOME"` | `$HOME` 读取当前账号的家目录变量。单引号保留格式字符串，`%s` 放入一个字符串，`\n` 换行。双引号把路径保留为一个参数。 |
| `cd /home`、`pwd` | `cd` 切换目录，`/` 开头的是绝对路径。成功切换通常没有输出，`pwd` 应显示 `/home`。 |
| `cd ~`、`pwd` | Bash 将 `~` 展开为家目录。示例账号通常回到 `/home/nvidia`。 |

**运行通关结果**　能在同一台机器人上得到两个不同的 `pwd` 输出，并说明 `/home` 是多个用户家目录常见的上一级，`$HOME` 属于当前账号。此时可自由切换可读目录，后续写操作集中放在自己的练习目录。

**借助 AI 学习**

> 假设我的账号是 nvidia，pwd 显示 /home，而家目录是 /home/nvidia。现在输入 cd ~ 后会看到什么？先让我预测，再解释哪个值改变了。

## 步骤 3　找到获准写入的位置

**原理**　名字相同的文件夹可以位于不同位置。登录后直接执行过 `mkdir liwei` 的同学，实际位置取决于当时的 `pwd`。检查目录类型、权限和属主能帮助你辨认。

**输入位置**　小派 SSH 窗口。名字不同就将下行的两个 `liwei` 换成自己的目录名。

```bash
ls -ld -- "$HOME/liwei" /home/liwei
```

`ls` 列出条目，`-l` 显示权限、属主等详情，`-d` 查看目录本身，`--` 标志选项解析结束。两个路径会分别检查；某个候选显示 `No such file or directory` 表示那一个不存在。例如输出开头可能是 `drwxr-xr-x`。首字母 `d` 代表目录，随后每三位依次是属主、属组、其他人的读 `r`、写 `w`、进入/穿过 `x` 权限。通过目录创建或移除条目还需要对应目录的进入权限。

先核对哪一个确实分配给你。两处都存在时，可以用 `ls -la 路径` 查各自内容，`-a` 会包含名称以点开头的项目。随后**单独**执行：

```bash
read -r -p '输入自己的可写目录绝对路径，然后回车：' WORK
```

看到提示后输入实际答案，例如 `/home/nvidia/liwei` 或 `/home/liwei`。这里输入的是路径，不要额外加引号。`read` 读取你键入的一行，`-r` 原样保留反斜杠，`-p` 显示提示文字，末尾的 `WORK` 是保存答案的变量名。在 Bash 提示符再次出现后，输入：

```bash
cd -- "$WORK" && pwd -P
```

`&&` 使右边的命令只在左边成功时执行。`pwd -P` 显示解析符号链接后的实际位置。**核对输出属于分配给你的目录后**，再输入下面三行：

```bash
export LAB="$WORK/mini_pi_course"
mkdir -p -- "$LAB"
cd -- "$LAB" && pwd -P
```

1. `LAB=…` 给课程目录取一个变量名，等号两边不加空格。`export` 也让该窗口启动的子程序能读到这个变量。
2. `mkdir` 创建目录，`-p` 会建立缺少的上级目录，已有的课程目录可以继续使用。
3. 进入课程目录并打印路径。已有文件时先看 `ls -A`，`-A` 显示隐藏项并排除 `.` 与 `..`。

**运行通关结果**　屏幕最后一行等于自己的完整路径，如 `/home/nvidia/liwei/mini_pi_course`。若提示 `Permission denied`，用 `ls -ld` 再确认目录和权限。**换到新的 SSH 窗口时**，重新执行本步骤的 `read`、`export LAB=…`、`cd -- "$LAB"`，即可恢复工作位置。

**借助 AI 学习**

> 我的 ls -ld 输出中，目录以 drwxr-xr-x 开头。请让我按“目录类型、属主、属组、其他人”拆解它，接着问我怎样判断课程文件最终会建在哪里。

## 步骤 4　在新目录里写一份动作记录

**原理**　Linux 用文件保存文本。终端中的普通程序往“标准输出”写文字；`>` 可以把输出送进文件。它会覆盖同名文件，所以本次先建一个全新的小目录。

**输入位置**　已完成步骤 3 的 SSH 窗口：

```bash
RUN=$(mktemp -d -- "${LAB:?请先设置 LAB}/files.XXXXXX") && cd -- "$RUN"
pwd -P
printf '%s\n' forward left stop > actions.txt
cat -n actions.txt
wc -l actions.txt
```

| 行 | 说明 |
| --- | --- |
| 1 | `mktemp -d` 创建新目录，末尾六个 `X` 会换成随机字符。`${LAB:?…}` 在 LAB 未设置或为空时提示错误，避免建到意外位置。`$(…)` 把新目录路径存入 `RUN`，随后切换进去。 |
| 2 | 确认实际位置以 `mini_pi_course/files.随机字符` 结尾。 |
| 3 | `printf` 将同一格式应用到后面三个词，每词一行。`actions.txt` 是相对路径，写入当前小目录。 |
| 4 | `cat -n` 读文件并为显示的每行加行号，文件正文仍然只有三个词。 |
| 5 | `wc -l` 数换行符。前面的写法在第三个词末尾也写入了换行。 |

**运行通关结果**　看到的有效内容如下，行号前后空格数可能不同。

```text
1  forward
2  left
3  stop
3 actions.txt
```

**借助 AI 学习**

> 我写了三行动作，cat -n 能看见第三行，但 wc -l 只有 2。请用“换行符”引导我找原因，再让我说出怎样生成末行也有换行的文件。

## 步骤 5　复制、查找、编辑与清理自己的文件

**原理**　`.` 代表当前目录，`..` 代表上一级。命令之间既能通过文件交换信息，也能用管道符 `|` 把前一条命令的输出交给后一条命令。

**输入位置**　仍在刚才的 `files.随机字符` 小目录内，逐行执行：

```bash
cp -i actions.txt draft.txt
printf '%s\n' right >> draft.txt
tail -n 2 draft.txt
grep -n 'right' draft.txt
cd ..
find "$RUN" -type f -name '*.txt'
cat "$RUN/draft.txt" | wc -l
cd -- "$RUN"
mv -i draft.txt edited.txt
ls -1
```

| 指令 | 操作与预期结果 |
| --- | --- |
| `cp -i …` | 把原文件复制成副本。目标已存在时，`-i` 先询问是否覆盖。 |
| `printf … >> draft.txt` | `>>` 在已有内容后追加，因此副本多出 `right` 一行。 |
| `tail -n 2 …` | 只显示末尾两行，依次是 `stop`、`right`。 |
| `grep -n …` | 搜索含有 `right` 的行，`-n` 加行号，预期 `4:right`。 |
| `cd ..` | 回到课程目录。RUN 变量仍保存原来那个小目录的绝对路径。 |
| `find … -type f -name '*.txt'` | 从 RUN 向下遍历，匹配普通文件（`f`）和指定名称。单引号让星号交给 `find` 解释。预期找到两个 .txt 文件。 |
| `cat … \| wc -l` | 让 `wc` 对收到的文本数行，应显示 `4`；原始 `actions.txt` 仍只有三行。 |
| `cd -- "$RUN"` | 回到小目录。 |
| `mv -i …` | 在同一目录把副本改名为 `edited.txt`，重名时询问。 |
| `ls -1` | 数字一表示每个名称占一行。现在应有 `actions.txt`、`edited.txt`。 |

然后尝试交互编辑。先输入 `command -v nano`，它会输出编辑器的实际路径。若有结果，输入 `nano -I edited.txt` 打开副本，`-I` 忽略个人编辑器配置。将第二行 `left` 改成 `turn_left`，按 **Ctrl+O**、**Enter** 保存，再按 **Ctrl+X** 退出。若只有 `vi`，可用 `vi edited.txt` 打开，按 `i` 编辑，按 Esc 后输入 `:wq` 并回车写入和退出。两种编辑器都不可用时，在此小目录用 `printf '%s\n' forward turn_left stop right > edited.txt` 重写副本。用下面两条指令核对实际保存的文件：

```bash
grep -n 'turn_left' edited.txt
cat -n actions.txt
```

如果想体验删除，先确认 `pwd -P` 仍是本次 RUN。在此目录单独运行 `touch discard.tmp` 新建一个空标记，再运行 `rm -i -- discard.tmp`。`rm` 删除指定条目，`-i` 会询问。看清文件名后输入 `y` 回车，最后用 `ls -1` 验证。

**运行通关结果**　副本显示 `2:turn_left`。原文件第 2 行仍为 `left`，第 3 行仍为 `stop`。能解释为什么改名和编辑副本不会改变原文件。

**借助 AI 学习**

> 请给我一个只有 original.txt 与 draft.txt 的小例子，让我先预测 cp、>>、grep -n 和 mv 之后两个文件各有什么；我回答后请指出第一处预测错误。

## 步骤 6　把本仓库从电脑传到小派

**原理**　`scp` 通过 SSH 复制文件。命令左边可以是本机文件夹，右边的 `账号@地址:远端目录/` 表示另一台机器上的目标。复制完成后，两个文件夹是各自独立的副本。

1. 在电脑上解压课程资料或从 GitHub 下载并解压。定位**直接含有 `README.md`、`docs`、`examples` 的文件夹**，将它命名为 `minipi-guide`。如果展开后有多层，选择真正包含这些条目的那一层。若你已在电脑上做过视觉实验，请从新解压的课程副本执行本次传输；`scp -r` 会把目录里的 Windows 虚拟环境、下载的权重和结果图也一起复制。
2. 在 Windows 文件资源管理器中进入这个文件夹的**上一级目录**，在地址栏输入 `powershell` 并回车。另保留已经登录小派的 SSH 窗口。
3. 在新出现的**本机 PowerShell** 窗口检查源目录：

```powershell
Get-ChildItem .\minipi-guide -Name
```

`Get-ChildItem` 列出条目，`.\` 表示 Windows 当前目录，`-Name` 仅显示名称。能看到 `README.md` 和 `examples` 再传输。步骤 3 已在远端创建 LAB；在本机 PowerShell **分别**运行下面两条，每次先回答提示再运行下一条：

```powershell
$robot = Read-Host '输入实际的登录目标，例如 nvidia@192.168.1.131'
$dest = Read-Host '输入步骤 3 打印的远端 mini_pi_course 绝对路径'
```

`Read-Host` 从键盘读一行。本机的 `$robot` 存登录目标，`$dest` 存远端目录，示例为 `/home/nvidia/liwei/mini_pi_course`。再输入：

```powershell
scp -r .\minipi-guide "${robot}:$dest/"
```

`-r` 递归复制整个文件夹，`${robot}` 用花括号标明变量名边界，紧随其后的冒号分隔主机与远端路径。若目标已存在同名仓库，重复复制会更新其中的同名文件。自己改的练习副本可放到 LAB 的其他子目录。

回到**小派 SSH 窗口**，验证落点：

```bash
cd -- "$LAB/minipi-guide" && pwd -P
ls README.md examples/basics/motion_values.py
```

**运行通关结果**　`pwd -P` 以 `mini_pi_course/minipi-guide` 结尾，`ls` 列出 README 和 Python 示例两个文件名。看到 `cannot stat` 时，回查是否多套一层解压目录。用完 SSH 后可键入 `exit` 回车，结束远端 shell，回到本机提示符；再次登录时按步骤 3 恢复变量。

**借助 AI 学习**

> 我有本机 PS 和远端 Bash 两个窗口，文件在本机，目标目录在小派。请让我先判断 scp 应在哪个窗口输入，再让我解释命令中冒号两边的内容；用示例路径即可。

**资料**　SSH 的连接、认证与主机密钥可查 OpenSSH 手册。路径、文件与文本工具可查 GNU 手册。[OpenSSH 的 ssh(1)](https://man.openbsd.org/ssh) · [scp(1)](https://man.openbsd.org/scp) · [GNU Coreutils](https://www.gnu.org/software/coreutils/manual/coreutils.html)

[返回学习目录](../README.md) · [继续学习 Python](02-python.md)
