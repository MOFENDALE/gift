# 平安镇 · 醒狮拜年

## Git 协作

项目远端 `origin` 为 `https://github.com/MOFENDALE/gift.git`，默认分支 `main`。以下流程适用于每轮代码、资源、测试和文档修改，包括开发总控窗口。

1. 动手前先执行 `git status -sb`，核对当前分支和远端，在 `main` 上执行 `git pull --ff-only origin main`。拉取成功后开始修改。保留其他窗口和用户的未提交工作，遇到重叠修改先核对归属。
2. 完成一轮改动后，更新受影响的开发文档，运行相关检查。小程序回归在仓库根目录执行 `node 醒狮拜年小程序/tests/local.cjs`。更换图层后先执行 `node 醒狮拜年小程序/tools/pack-preview.cjs`，一并提交预览图层。
3. 只暂存本轮相关文件，检查 `git diff --cached`，提交后在 `main` 上执行 `git push origin main`。并行开发由总控统一集成和推送，避免多个窗口同时操作同一工作区的索引。
4. 远端有并发提交时，先获取最新提交，将本轮尚未推送的提交变基到最新远端，解决冲突并复测后再推送。禁止强推或覆盖他人工作。
5. 用 `git ls-remote origin refs/heads/main` 和 `git status -sb` 核实提交已到达远端。交付时给出提交号和同步结果。同步失败时保留本地成果并说明阻塞。
