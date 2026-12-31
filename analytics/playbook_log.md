# 頻道策略設定變更紀錄 Playbook log

## 2026-11-25

**上次變更的檢討：** 變更紀錄是空的，playbook 仍是預設值，沒有正在評估的變更。script_format 的 A/B 測試鎖定到 12-02，但 answer_first 在三個平台的第 3 天和第 7 天中位數都還是 n/a，目前只有 classic 的資料（YouTube 第 7 天 22、Instagram 90.5、Threads 8.5），所以還不能判斷哪個格式比較好。為了不干擾這個測試，本週不動腳本相關欄位（開頭、方法深度、結尾、長度）。self-review 的建議多半在 playbook 之外，例如檢查上架狀態和做 talk show 第 2 集；它也提醒題材的好壞受帳號成長影響，證據不足以設定 favor_topics 或 avoid_topics，所以本週不提出變更。

- 本週不改。

## 2026-11-28

**上次變更的檢討：** 變更紀錄中沒有正在評估的變更，11-25 的決定是本週不改。script_format 的 A/B 測試鎖定到 12-02，answer_first 目前只有 2 支片的第 3 天數據：YouTube 33 對 classic 15，Instagram 45.5 對 92，Threads 3 對 6。第 7 天都還是 n/a，樣本太少、方向也不一致，現在判斷還太早。

- 本週不改。

## 2026-12-01

**上次變更的檢討：** 變更紀錄中沒有正在評估的變更，11-25 和 11-28 都決定不改。script_format 的 A/B 測試 12-02 後才能改，但 answer_first 目前只有 3 支片的第 3 天數據：YouTube 31 對 classic 15，Instagram 56 對 88，Threads 4 對 6。第 7 天三個平台都還是 n/a，方向也不一致，現在下結論太早，應繼續 alternate。

- 本週不改。

## 2026-12-04

**上次變更的檢討：** 變更紀錄中沒有正在評估的變更，11-25、11-28、12-01 都決定不改。script_format 的 A/B 測試已可解鎖，但 answer_first 只有 5 支片的第 3 天、3 支片的第 7 天數據，classic 則有 60 支以上。目前方向不一致：YouTube 上 answer_first 較好（第 3 天 24 對 15、第 7 天 30 對 22），Instagram 較差（56 對 88、56 對 93），Threads 也較差（4 對 6）。樣本仍太少，判斷還太早，應繼續 alternate。

- 本週不改。

## 2026-12-07

**上次變更的檢討：** Instagram 英文版在 12-04 恢復，是一個為期兩週的測試。到今天才 3 天，英文短片只有少數幾支，現在判斷還太早，繼續測試。script_format 的 A/B 測試中，answer_first 目前只有第 3 天 6 支、第 7 天 4 支的數據。YouTube 上它仍領先 classic（第 3 天 23.5 對 15、第 7 天 29 對 22）；Instagram 兩者幾乎相同（89 對 90、89 對 93），上週 Instagram 的落差已縮小；Threads 則略差（3 對 6），但這是個位數的差距。樣本仍少，方向也不一致，應繼續 alternate。

- 本週不改。

## 2026-12-10

**上次變更的檢討：** Instagram 英文版從 12-04 恢復，才 6 天，屬於兩週測試，現在判斷還太早。目前看得到的 instagram/en 短片只有 3-5 次（例如名人搜尋 en 3 次，zh 1149 次），偏弱，但英文片數量太少，也還沒到第 10 天。另外得看 Instagram 中文 reels 有沒有比 12-04 前下滑，所以繼續測到 12-18 左右再決定。script_format 的 A/B 測試已可解鎖，answer_first 現在有第 3 天 10 支、第 7 天 6 支的數據：YouTube 仍領先（第 3 天 27.5 對 15、第 7 天 26.5 對 22.5），第 7 天的差距已縮小；Instagram 略輸（84 對 90、89 對 93）；Threads 是個位數的差距（4.5 對 6）。方向不一致，answer_first 的樣本也少，所以沒有明確贏家，繼續 alternate。

- 本週不改。

## 2026-12-13

**上次變更的檢討：** Instagram 英文版自 12-04 恢復，是兩週測試，到今天約 9 天。自評顯示已滿幾天的 5 支中，英文多半只有 30 多次，明顯低於中文，也低於停發前的 57-121 次；不過本次 Instagram 沒有回傳 insights，無法核對中文 reels 是否比 12-04 前下滑。現在判斷仍太早，照原訂測到 12-18 左右再決定去留。script_format 的 A/B 測試已可解鎖，但三個平台方向仍不一致：YouTube 上 answer_first 較好（第 3 天 31 對 15，第 7 天 28 對 23）；Instagram 略輸（84 對 90，89 對 93）；Threads 是個位數差距（4.5 對 6）。answer_first 第 7 天只有 6-7 支，沒有明確贏家，繼續 alternate。

- 本週不改。

## 2026-12-16

**上次變更的檢討：** 變更紀錄中沒有正在評估的 playbook 變更，前幾次都決定不改。Instagram 英文版測試（12-04 到 12-16）已結束：英文 reels 約只有過去一半的觀看，english_platforms 已是空的，不需要再改。script_format 的 A/B 測試已可解鎖，但方向仍不一致。YouTube 上 answer_first 較好：第 3 天 35 對 15（n=11），第 7 天 30 對 23（n=9）。Instagram 是主要的觀看來源，answer_first 在這裡略輸：84 對 90、89 對 93。Threads 則是個位數的差距：4.5 對 6。answer_first 第 7 天只有 6 到 9 支，三個平台沒有共同的贏家，所以繼續 alternate。

- 本週不改。

## 2026-12-19

**上次變更的檢討：** 變更紀錄裡沒有正在評估的 playbook 變更。Instagram 英文版測試已在 12-16 結束，english_platforms 也已清空，不需要再處理。script_format 的 A/B 測試已可解鎖，但三個平台仍沒有共同的贏家：YouTube 上 answer_first 較好（第 3 天 36 對 15，n=12；第 7 天 36 對 23，n=10）；Instagram 是主要觀看來源，answer_first 在這裡略輸（第 3 天 84 對 90，第 7 天 89 對 93，第 7 天只有 n=6）；Threads 只差個位數（4.5 對 6）。因此繼續 alternate。

- 本週不改。

## 2026-12-22

**上次變更的檢討：** 變更紀錄裡沒有正在評估的 playbook 變更。script_format 的 A/B 測試已可解鎖，但仍沒有共同的贏家。YouTube 上 answer_first 的領先擴大：第 3 天 36 對 16（n=14），第 7 天 47 對 23（n=12）。Instagram 是主要觀看來源，answer_first 在這裡仍略輸：第 3 天 84 對 90，第 7 天 89 對 93，第 7 天只有 n=6。本次 Instagram 和 Threads 都沒有回傳 insights，這兩個平台的數字可能沒有更新。Threads 只差個位數（4.5 對 6）。因此繼續 alternate。

- 本週不改。

## 2026-12-25

**上次變更的檢討：** 變更紀錄裡沒有正在評估的 playbook 變更。script_format 的 A/B 測試已可解鎖，但仍沒有三個平台共同的贏家。YouTube 上 answer_first 的領先繼續擴大：第 3 天 36 對 15（n=16），第 7 天 52 對 24（n=13）。Instagram 是過去的主要觀看來源，answer_first 在這裡仍略輸：第 3 天 84 對 90，第 7 天 89 對 93，第 7 天只有 n=6。而且 Instagram 和 Threads 都沒有回傳 insights，自評也指出 12-07 後 Instagram 沒有發文，這兩個平台的數字其實停在舊資料。Threads 只差個位數（4.5 對 6）。因此繼續 alternate，等 Instagram 恢復發文、insights 修好、有新數據後再判斷。

- 本週不改。

## 2026-12-28

**上次變更的檢討：** 變更紀錄裡沒有正在評估的 playbook 變更，前幾次都決定不改。script_format 的 A/B 測試已經可以解鎖。YouTube 上 answer_first 仍明顯領先：第 3 天 34 對 16（n=18），第 7 天 47 對 24（n=16）。不過 Instagram 自 12-07 後沒有發文，Instagram 和 Threads 也都沒有回傳 insights，這兩個平台的數字停在舊資料。舊資料裡 answer_first 在 Instagram 略輸（第 7 天 89 對 93，只有 n=6），Threads 只差個位數（4.5 對 6），三個平台沒有共同的贏家，所以繼續 alternate。自評的建議多半在 playbook 之外，例如上架檢查、開頭句對照、恢復 follow-up 和股市系列，沒有數字明確指向要改哪個欄位，因此本週不改。

- 本週不改。

## 2026-12-31

**上次變更的檢討：** 變更紀錄裡沒有正在評估的 playbook 變更，前幾次都決定不改。script_format 的 A/B 測試已可解鎖。YouTube 上 answer_first 仍領先：第 3 天 34 對 17.5（n=18），第 7 天 42 對 24（n=17）。不過第 7 天的差距比 12-28 的 47 對 24 略為縮小。Instagram 自 12-07 後沒有發文，Instagram 和 Threads 也都沒有回傳 insights，所以這兩個平台的數字停在舊資料。舊資料裡 answer_first 在 Instagram 略輸（第 7 天 89 對 93，n=6），在 Threads 只差個位數（4.5 對 6）。三個平台沒有共同的贏家，所以繼續 alternate，本週不改。

- 本週不改。
