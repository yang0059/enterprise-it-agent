# GitHub 網頁交件
1. 解壓 ZIP，開啟 https://github.com/new；建立 enterprise-it-agent 空 repo，老師需有權限檢視。
2. 網頁 Add file → Upload files，將資料夾內部檔案及資料夾完整上傳，不能只放 ZIP。確認 .github/workflows/ci.yml 及 .devcontainer/devcontainer.json 隱藏目錄也已上傳；若未上傳，可用 Add file → Create new file 逐一建立。Commit changes。
3. Actions 頁面看實際 CI，保存成功 run 證據；失敗請修正。Codespaces 若可用，啟動 python -m agent.server，透過 Ports 開啟私有 port 8000；也可在本機直接執行。
4. 完成實際驗證及組員貢獻後，建立 Release 並指定新 tag v1.0（target main）；確認 /tree/v1.0 的最終版本。
5. 交 https://github.com/你的帳號/enterprise-it-agent ，確認老師可查看。不要只提交 ZIP。
