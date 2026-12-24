# v06 实现核对

状态：v06 代码已完成，未在 MATLAB 执行。只登记 S1，不实现订单、数据或 S2。公共数值、S1 七项检查、可选项、30 分钟累计上限和统计工具箱缺失时的 ERROR 规则保持不变。

| 项目 | 实现与离线检查 |
|---|---|
| L1 设置拆分 | config.m 保存公共定义；stageS1.m 保存七个设置字段；stageRegistry.m 只登记已实现阶段。两个标签文件按生成的全文核对，不允许夹带其他代码或注释。 |
| L2 依赖边界 | stage_versions.json 分 framework 和 stages；阶段由 revision 与依赖摘要绑定，框架另算版本。package_t1.py 从清单获取阶段名称。 |
| L3 平台 | 检查点、开始标记和 summary.json 记录 platform 与 frameworkVersion；沿用要求 MATLAB 版本和平台相同，框架版本只作记录。 |
| L4 进程组 | 启动前设置 KILL_ON_JOB_CLOSE，失败就不启动。正常取得退出码后取消；取消失败保留退出码并写日志。超时、异常和中断保留设置。 |
| L5 检查器 | tests/ 下每个文件均须登记；临时替身阶段覆盖第 4 章九种情形。文档检查拒绝连续三个以上问号，并核对版本更新标题与 README 链接。 |
| L6 发布 | v06；ZIP 固定时间为 (2026, 12, 24, 14, 0, 0)。本指南进入打包名单；review_v05.md 保留原文件，移出名单。 |

## 第 4 章情形的检查

verify_t1.py 的九个独立 test_chapter4_* 方法依次检查：登记新阶段、逐个修改九个框架文件、修改独有计算文件、修改共用计算文件、漏列间接依赖、登记文件夹带语句或块注释、revision 增加及非法值、漏列 tests/fixtures 文件、只改文档或 Python。每次从可通过的临时副本开始，比较变化标签集合完全相等。另查动态引用、大小写不符、缺文件、多列框架或不可达计算文件、错误清单结构、未登记阶段及标签夹带代码。

## Updating computation versions

1. 先完成计算源码、测试和设置修改，再更新清单。framework.files 固定为九个框架文件；stages 的顺序就是登记顺序，S1 必须第一。所有 files 升序且无重复。revision 必须是不小于 1 的整数，不接受布尔值。
2. S1.files 覆盖全部 .m 和 tests/ 文件，codeVersion.m、stageRegistry.m 两个标签文件除外。其他阶段从 stage<名称>.m 沿字面 rap.xxx 引用求闭包，遇到框架或标签停止；显式输入文件须人工列入。禁止通过动态调用隐藏依赖。
3. 摘要对每段数据先写 8 字节大端长度，再写原字节。阶段先写 revision 标签及其十进制值，再按清单顺序写路径和文件字节；框架只写路径和文件字节。计算版本为 c 加摘要前 16 位，框架版本为 f 加摘要前 16 位，另保存完整 SHA-256。
4. 使用 package_t1.computed_versions() 获取应有值，更新清单及 code_version_text()、stage_registry_text() 生成的完整标签文件。两个标签文件不参与摘要。之后再改 .m 或 tests/ 文件须重新计算；改框架还须更新框架版本。
5. 运行 `python -B tools/transitions.py` 和 `python -B tools/verify_t1.py`。这些命令不启动 MATLAB，不写发布 ZIP。Hub 负责后续核查及提交。

## 什么时候必须重跑，什么时候不用

- 阶段计算文件、设置或显式输入变化：使用它的阶段都要重跑。config.m 是公共依赖，修改它会使使用它的阶段重跑。
- 框架修改影响某阶段结果：增加该阶段 revision，强制重跑。纯编排修改只更新框架版本，其他阶段可沿用。
- S1 会跑全部测试，所以新增阶段、修改任何 MATLAB 或 tests/ 文件都更新 S1，两个标签文件除外。
- 只登记别的阶段，不改变已有非 S1 阶段的计算版本。只改文档、Python 工具或发布标签，不改变任何计算版本。
- MATLAB 版本或 computer 平台不同：不沿用旧结果；同一计算目录的累计时间保留。旧开始标记仍计费后删除，不沿用其结果。summary.json 平台不同不能自动推进。
- 只有框架或发布标签不同：可沿用，检查点保留原始 frameworkVersion、codeVersion 和 attemptId。本轮只改文档及 Python 检查器，S1 与框架版本号均保持不变。

## 新增 MATLAB 测试

recoveryTest.m 只替换 newFolder 的设置来源，并在 methods (Test) 末尾增加 platformMismatch、frameworkOnlyChangeKeepsWork、summaryPlatformPreventsAdvance、platformMarkerChargesWithoutReuse。原有 73 项测试保留，现共 77 项（27 + 50）。四项使用现有替身写法，已编写，未在 MATLAB 执行。

## 进程组检查的范围

tools/check_windows_job.py 使用 Python 标准库 ctypes 和 Windows Job Object，只启动自己创建且有最长存活时间的 Python 子孙进程。用文件锁先确认存活，再确认结束；分别检查超时、无关见证进程存活、启动脚本被强行结束后子孙退出。结果写入 out/，不记录绝对路径或用户名。脚本已编写，未运行，不属于验收命令。离线只检查语法和 Windows 结构体布局，并用替身覆盖设置失败、正常结束、超时、中断及取消失败。

启动脚本进程结束时整组随之结束。WaitForSingleObject 等待期间，Ctrl+C 通常要等本次等待返回才抛出 KeyboardInterrupt，不能保证立即停止。attach 外层捕获 BaseException，中断时也结束挂起进程并原样抛出。创建挂起进程返回到进入保护区、以及加入进程组前被强行结束，仍可能留下未运行用户代码的挂起进程；本次未消除这个极小空档。正常结束时先取消设置再关闭进程组，保持原有行为。

## 已知限制与后续阶段约定

路径字符串指定的输入无法自动发现，必须人工登记并审查。静态分析连注释和字符串里的 rap 引用也计算，可能保守地多报依赖。read_member 仍限于 128 KB 以内的 LF UTF-8 文件；大数据需以后另行设计。同一目录换平台会覆盖同名旧检查点，与 MATLAB 版本不同时相同。

以后阶段设置也必须恰有相同的七个字段。probe 调用 stageFailure、StageStore.temporary 和 writeText 时应显式传自己的阶段或阶段名；默认取第一个阶段 S1，本次不改默认行为。config.m 是共用文件，改它会使使用它的阶段重跑。

现成工具取舍：复用本仓库打包器、独立转移表和离线检查器，配合 Python 官方标准库，无额外安装成本。MathWorks 官方 requiredFilesAndProducts 需要启动 MATLAB，本任务禁止，采用保守字面引用检查；第三方 pywin32、psutil 需要额外依赖，不采用。本次不联网、不安装。工具登记表和 .learnings 不在允许写入范围，工具登记留待维护者处理，修正经验保存在 AI 记录中。

## 本轮文档返工

上轮中文通过未指定 UTF-8 的 PowerShell 管道写入 Python，落盘时变成字面问号。当前重写损坏段落，保留 AI 记录的旧条目；中文通过 Unicode 转义传输或直接补丁写入，并从原始字节重新读取检查 UTF-8、LF 和正文。新增文档完整性检查与损坏注入检查，避免问号串和失效标题再次漏检。MATLAB 源码、测试、清单和版本标签本轮不修改。
