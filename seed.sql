-- 🏪 사장톡 시드 데이터 (자동 생성: tools/build_seed.py) — 다시 실행하지 말고 빌더를 고쳐 재생성
DELETE FROM sj_votes WHERE voter_key LIKE 'seed-vote-%';
DELETE FROM sj_comments WHERE is_seed = 1;
DELETE FROM sj_posts WHERE is_seed = 1;
INSERT INTO sj_posts (id, category, industry, title, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, views, is_notice, is_hidden, is_seed, created_at, updated_at) VALUES (1, 'free', 'etc', '📢 사장톡 이용 안내 — 가입 없이 익명으로 쓰는 법', '사장톡은 자영업자·소상공인 사장님들이 가입 없이 익명으로 이야기하는 공간입니다.

• 닉네임은 기본 ''ㅇㅇ''이고, 업종 프리셋(치킨집·카페사장 등)으로 바꿔도 됩니다.
• 글마다 IP 앞 두 자리만 표시됩니다(예: 치킨집(121.134)).
• 글·댓글 삭제는 작성할 때 정한 숫자 4자리 비밀번호로 합니다.
• 실제 상호·성명·전화번호·계좌번호 같은 개인정보는 적지 마세요.
• 광고·불법 금융·도박·성인·스팸 링크는 자동으로 차단됩니다.
• 신고가 3회 누적된 글·댓글은 자동으로 가려집니다.

편하게 털어놓고, 서로 힘이 되어 주세요.', '사장톡지기', '10.0', 'seed-ip-1', 'seed-account-disabled', '', 4120, 1, 0, 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u1', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u2', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u3', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u4', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u5', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u6', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u7', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u8', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u9', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u10', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u11', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u12', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u13', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u14', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u15', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u16', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u17', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u18', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u19', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u20', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u21', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u22', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u23', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u24', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u25', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u26', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u27', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u28', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u29', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u30', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u31', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u32', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u33', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u34', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u35', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u36', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u37', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u38', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u39', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u40', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u41', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u42', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u43', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u44', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u45', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 1, 'seed-vote-p1-u46', 1, '2026-12-18T00:00:00.000Z', '2026-12-18T00:00:00.000Z');
INSERT INTO sj_posts (id, category, industry, title, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, views, is_notice, is_hidden, is_seed, created_at, updated_at) VALUES (2, 'vent', 'delivery', '배달앱 수수료 30% 찍히는 거 보고 현타 왔습니다', '어제 배달 정산서 열어봤는데 한 건에 2만 원짜리 주문이 수수료·광고비·쿠폰 부담 빼고 나면 1만 4천 원도 안 남네요.

배달앱 수수료가 주문 금액의 10% 안팎인 건 알았는데, 배달비 지원에 가게 부담 프로모션까지 붙으니까 체감은 30% 가까워요.

포장 주문으로 돌려보내려고 문 앞에 안내 붙였는데, 손님들은 그냥 앱에서 시켜요. 다들 어떻게 버티고 계세요?', '배달만', '121.134', 'seed-ip-2', 'seed-account-disabled', '', 1840, 0, 0, 1, '2026-12-22T00:10:00.000Z', '2026-12-22T00:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 2, 'seed-vote-p2-u1', 1, '2026-12-22T00:10:00.000Z', '2026-12-22T00:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 2, 'seed-vote-p2-u2', 1, '2026-12-22T00:10:00.000Z', '2026-12-22T00:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 2, 'seed-vote-p2-u3', 1, '2026-12-22T00:10:00.000Z', '2026-12-22T00:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 2, 'seed-vote-p2-u4', 1, '2026-12-22T00:10:00.000Z', '2026-12-22T00:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 2, 'seed-vote-p2-u5', 1, '2026-12-22T00:10:00.000Z', '2026-12-22T00:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 2, 'seed-vote-p2-u6', 1, '2026-12-22T00:10:00.000Z', '2026-12-22T00:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 2, 'seed-vote-p2-u7', 1, '2026-12-22T00:10:00.000Z', '2026-12-22T00:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 2, 'seed-vote-p2-u8', 1, '2026-12-22T00:10:00.000Z', '2026-12-22T00:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 2, 'seed-vote-p2-u9', 1, '2026-12-22T00:10:00.000Z', '2026-12-22T00:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 2, 'seed-vote-p2-u10', 1, '2026-12-22T00:10:00.000Z', '2026-12-22T00:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 2, 'seed-vote-p2-u11', 1, '2026-12-22T00:10:00.000Z', '2026-12-22T00:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 2, 'seed-vote-p2-u12', 1, '2026-12-22T00:10:00.000Z', '2026-12-22T00:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 2, 'seed-vote-p2-u13', 1, '2026-12-22T00:10:00.000Z', '2026-12-22T00:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 2, 'seed-vote-p2-u14', 1, '2026-12-22T00:10:00.000Z', '2026-12-22T00:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 2, 'seed-vote-p2-u15', 1, '2026-12-22T00:10:00.000Z', '2026-12-22T00:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 2, 'seed-vote-p2-u16', 1, '2026-12-22T00:10:00.000Z', '2026-12-22T00:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 2, 'seed-vote-p2-u17', 1, '2026-12-22T00:10:00.000Z', '2026-12-22T00:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 2, 'seed-vote-p2-u18', 1, '2026-12-22T00:10:00.000Z', '2026-12-22T00:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 2, 'seed-vote-p2-u19', 1, '2026-12-22T00:10:00.000Z', '2026-12-22T00:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 2, 'seed-vote-p2-u20', 1, '2026-12-22T00:10:00.000Z', '2026-12-22T00:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 2, 'seed-vote-p2-u21', 1, '2026-12-22T00:10:00.000Z', '2026-12-22T00:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 2, 'seed-vote-p2-u22', 1, '2026-12-22T00:10:00.000Z', '2026-12-22T00:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 2, 'seed-vote-p2-u23', 1, '2026-12-22T00:10:00.000Z', '2026-12-22T00:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 2, 'seed-vote-p2-u24', -1, '2026-12-22T00:10:00.000Z', '2026-12-22T00:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 2, 'seed-vote-p2-u25', -1, '2026-12-22T00:10:00.000Z', '2026-12-22T00:10:00.000Z');
INSERT INTO sj_posts (id, category, industry, title, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, views, is_notice, is_hidden, is_seed, created_at, updated_at) VALUES (3, 'money', 'delivery', '배달앱 정산서 이번 달 내역 그대로 공유합니다 (수수료 편)', '한 달 정산서를 뜯어보면 항목이 꽤 많아요. 이번 달 기준 제 가게 숫자입니다.

• 총 주문 412건 / 매출 1,180만 원
• 중개 수수료 11.5% → 135만 원
• 배달비 가게 부담 12만 원
• 가게 쿠폰·할인 부담 38만 원
• 광고비(오픈서치·전단) 21만 원

빼고 나면 실매출은 974만 원 정도. 여기서 재료비·인건비·임대료 들어가면 남는 게 없어요.

다른 분들은 배달 비중 몇 %로 가져가시나요? 저는 70%라서 줄이는 게 숙제네요.', '치킨집', '175.223', 'seed-ip-3', 'seed-account-disabled', '', 2310, 0, 0, 1, '2026-12-22T05:20:00.000Z', '2026-12-22T05:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 3, 'seed-vote-p3-u1', 1, '2026-12-22T05:20:00.000Z', '2026-12-22T05:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 3, 'seed-vote-p3-u2', 1, '2026-12-22T05:20:00.000Z', '2026-12-22T05:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 3, 'seed-vote-p3-u3', 1, '2026-12-22T05:20:00.000Z', '2026-12-22T05:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 3, 'seed-vote-p3-u4', 1, '2026-12-22T05:20:00.000Z', '2026-12-22T05:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 3, 'seed-vote-p3-u5', 1, '2026-12-22T05:20:00.000Z', '2026-12-22T05:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 3, 'seed-vote-p3-u6', 1, '2026-12-22T05:20:00.000Z', '2026-12-22T05:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 3, 'seed-vote-p3-u7', 1, '2026-12-22T05:20:00.000Z', '2026-12-22T05:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 3, 'seed-vote-p3-u8', 1, '2026-12-22T05:20:00.000Z', '2026-12-22T05:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 3, 'seed-vote-p3-u9', 1, '2026-12-22T05:20:00.000Z', '2026-12-22T05:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 3, 'seed-vote-p3-u10', 1, '2026-12-22T05:20:00.000Z', '2026-12-22T05:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 3, 'seed-vote-p3-u11', 1, '2026-12-22T05:20:00.000Z', '2026-12-22T05:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 3, 'seed-vote-p3-u12', 1, '2026-12-22T05:20:00.000Z', '2026-12-22T05:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 3, 'seed-vote-p3-u13', 1, '2026-12-22T05:20:00.000Z', '2026-12-22T05:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 3, 'seed-vote-p3-u14', 1, '2026-12-22T05:20:00.000Z', '2026-12-22T05:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 3, 'seed-vote-p3-u15', 1, '2026-12-22T05:20:00.000Z', '2026-12-22T05:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 3, 'seed-vote-p3-u16', 1, '2026-12-22T05:20:00.000Z', '2026-12-22T05:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 3, 'seed-vote-p3-u17', 1, '2026-12-22T05:20:00.000Z', '2026-12-22T05:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 3, 'seed-vote-p3-u18', 1, '2026-12-22T05:20:00.000Z', '2026-12-22T05:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 3, 'seed-vote-p3-u19', 1, '2026-12-22T05:20:00.000Z', '2026-12-22T05:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 3, 'seed-vote-p3-u20', 1, '2026-12-22T05:20:00.000Z', '2026-12-22T05:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 3, 'seed-vote-p3-u21', 1, '2026-12-22T05:20:00.000Z', '2026-12-22T05:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 3, 'seed-vote-p3-u22', 1, '2026-12-22T05:20:00.000Z', '2026-12-22T05:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 3, 'seed-vote-p3-u23', 1, '2026-12-22T05:20:00.000Z', '2026-12-22T05:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 3, 'seed-vote-p3-u24', 1, '2026-12-22T05:20:00.000Z', '2026-12-22T05:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 3, 'seed-vote-p3-u25', 1, '2026-12-22T05:20:00.000Z', '2026-12-22T05:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 3, 'seed-vote-p3-u26', 1, '2026-12-22T05:20:00.000Z', '2026-12-22T05:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 3, 'seed-vote-p3-u27', 1, '2026-12-22T05:20:00.000Z', '2026-12-22T05:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 3, 'seed-vote-p3-u28', 1, '2026-12-22T05:20:00.000Z', '2026-12-22T05:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 3, 'seed-vote-p3-u29', 1, '2026-12-22T05:20:00.000Z', '2026-12-22T05:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 3, 'seed-vote-p3-u30', 1, '2026-12-22T05:20:00.000Z', '2026-12-22T05:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 3, 'seed-vote-p3-u31', 1, '2026-12-22T05:20:00.000Z', '2026-12-22T05:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 3, 'seed-vote-p3-u32', -1, '2026-12-22T05:20:00.000Z', '2026-12-22T05:20:00.000Z');
INSERT INTO sj_posts (id, category, industry, title, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, views, is_notice, is_hidden, is_seed, created_at, updated_at) VALUES (4, 'tax', 'food', '연말 카드매출 부가세 준비 어떻게들 하세요?', '작년에 부가세 신고 때 카드사 정산 내역이랑 장부 숫자가 안 맞아서 고생했어요.

올해는 매달 말에 카드사 정산서랑 POS 매출을 맞춰 두려고 하는데, 다들 어떤 방식으로 정리하세요? 엑셀로 하시는 분들도 계신가요?

1월 신고 전에 미리 카드매출 빠진 거 없는지 확인할 방법도 알려주시면 감사하겠습니다.', '김밥집', '211.246', 'seed-ip-4', 'seed-account-disabled', '', 1260, 0, 0, 1, '2026-12-21T01:30:00.000Z', '2026-12-21T01:30:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 4, 'seed-vote-p4-u1', 1, '2026-12-21T01:30:00.000Z', '2026-12-21T01:30:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 4, 'seed-vote-p4-u2', 1, '2026-12-21T01:30:00.000Z', '2026-12-21T01:30:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 4, 'seed-vote-p4-u3', 1, '2026-12-21T01:30:00.000Z', '2026-12-21T01:30:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 4, 'seed-vote-p4-u4', 1, '2026-12-21T01:30:00.000Z', '2026-12-21T01:30:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 4, 'seed-vote-p4-u5', 1, '2026-12-21T01:30:00.000Z', '2026-12-21T01:30:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 4, 'seed-vote-p4-u6', 1, '2026-12-21T01:30:00.000Z', '2026-12-21T01:30:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 4, 'seed-vote-p4-u7', 1, '2026-12-21T01:30:00.000Z', '2026-12-21T01:30:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 4, 'seed-vote-p4-u8', 1, '2026-12-21T01:30:00.000Z', '2026-12-21T01:30:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 4, 'seed-vote-p4-u9', 1, '2026-12-21T01:30:00.000Z', '2026-12-21T01:30:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 4, 'seed-vote-p4-u10', 1, '2026-12-21T01:30:00.000Z', '2026-12-21T01:30:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 4, 'seed-vote-p4-u11', 1, '2026-12-21T01:30:00.000Z', '2026-12-21T01:30:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 4, 'seed-vote-p4-u12', -1, '2026-12-21T01:30:00.000Z', '2026-12-21T01:30:00.000Z');
INSERT INTO sj_posts (id, category, industry, title, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, views, is_notice, is_hidden, is_seed, created_at, updated_at) VALUES (5, 'staff', 'cafe', '알바생 주휴수당 이번에 처음 알았는데요', '주말에만 8시간씩 2일 나오는 알바생이 있는데, 이번 달 급여 계산하다가 주휴수당을 챙겨줘야 한다는 걸 알았어요.

14시간이면 주휴수당이 2.4시간치라고 하는데, 계산이 맞나요? 다음 주에 지난달까지 못 준 것도 같이 드려야 하는지 고민이에요.

애매하게 아는 게 제일 위험한 것 같아서 여쭤봅니다. 다들 시급 계산 어떻게 하시나요?', '카페사장', '118.235', 'seed-ip-5', 'seed-account-disabled', '', 980, 0, 0, 1, '2026-12-21T06:40:00.000Z', '2026-12-21T06:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 5, 'seed-vote-p5-u1', 1, '2026-12-21T06:40:00.000Z', '2026-12-21T06:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 5, 'seed-vote-p5-u2', 1, '2026-12-21T06:40:00.000Z', '2026-12-21T06:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 5, 'seed-vote-p5-u3', 1, '2026-12-21T06:40:00.000Z', '2026-12-21T06:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 5, 'seed-vote-p5-u4', 1, '2026-12-21T06:40:00.000Z', '2026-12-21T06:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 5, 'seed-vote-p5-u5', 1, '2026-12-21T06:40:00.000Z', '2026-12-21T06:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 5, 'seed-vote-p5-u6', 1, '2026-12-21T06:40:00.000Z', '2026-12-21T06:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 5, 'seed-vote-p5-u7', 1, '2026-12-21T06:40:00.000Z', '2026-12-21T06:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 5, 'seed-vote-p5-u8', 1, '2026-12-21T06:40:00.000Z', '2026-12-21T06:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 5, 'seed-vote-p5-u9', 1, '2026-12-21T06:40:00.000Z', '2026-12-21T06:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 5, 'seed-vote-p5-u10', -1, '2026-12-21T06:40:00.000Z', '2026-12-21T06:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 5, 'seed-vote-p5-u11', -1, '2026-12-21T06:40:00.000Z', '2026-12-21T06:40:00.000Z');
INSERT INTO sj_posts (id, category, industry, title, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, views, is_notice, is_hidden, is_seed, created_at, updated_at) VALUES (6, 'vent', 'retail', '진상 손님 썰 — 문 닫고 싶었습니다', '오늘 저녁 장사 중에 있었던 일입니다. 손님이 2만 원짜리 물건 사시고 카드 결제 취소를 세 번이나 요청하시더라고요. 영수증을 확인해 드렸는데도 "내 카드가 왜 이러냐"면서 소리를 지르셨어요.

옆에 기다리던 손님들이 다 쳐다보시고... 저도 참다가 "죄송하지만 다른 카드로 해 주시겠어요"라고 했더니 그냥 가버리셨습니다.

20년 장사하면서 이런 일이 처음은 아닌데, 오늘은 유독 힘드네요. 다들 이런 날은 어떻게 털어내세요?', '동네가게', '39.7', 'seed-ip-6', 'seed-account-disabled', '', 3420, 0, 0, 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u1', 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u2', 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u3', 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u4', 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u5', 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u6', 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u7', 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u8', 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u9', 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u10', 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u11', 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u12', 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u13', 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u14', 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u15', 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u16', 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u17', 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u18', 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u19', 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u20', 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u21', 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u22', 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u23', 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u24', 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u25', 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u26', 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u27', 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u28', 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u29', 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u30', 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u31', 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u32', 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u33', 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u34', 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u35', 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u36', 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u37', 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u38', 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u39', 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u40', 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u41', 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u42', 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u43', 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u44', 1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u45', -1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u46', -1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 6, 'seed-vote-p6-u47', -1, '2026-12-20T09:50:00.000Z', '2026-12-20T09:50:00.000Z');
INSERT INTO sj_posts (id, category, industry, title, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, views, is_notice, is_hidden, is_seed, created_at, updated_at) VALUES (7, 'tax', 'service', '소상공인 지원금 신청해 보신 분 있나요', '동네 상인회에서 소상공인 지원금 안내를 받았는데, 서류가 많아서 엄두가 안 나네요.

매출 감소 증빙이랑 사업자등록증, 임대차계약서까지 준비하라고 하는데, 직접 신청하신 분 계시면 후기 좀 부탁드립니다. 컨설팅 업체에 맡기는 건 수수료가 아까워서요.

어떤 지원금이 있고 신청 기간이 언제까지인지 아시는 분 알려주세요.', '세무걱정', '106.101', 'seed-ip-7', 'seed-account-disabled', '', 760, 0, 0, 1, '2026-12-19T02:20:00.000Z', '2026-12-19T02:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 7, 'seed-vote-p7-u1', 1, '2026-12-19T02:20:00.000Z', '2026-12-19T02:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 7, 'seed-vote-p7-u2', 1, '2026-12-19T02:20:00.000Z', '2026-12-19T02:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 7, 'seed-vote-p7-u3', 1, '2026-12-19T02:20:00.000Z', '2026-12-19T02:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 7, 'seed-vote-p7-u4', 1, '2026-12-19T02:20:00.000Z', '2026-12-19T02:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 7, 'seed-vote-p7-u5', 1, '2026-12-19T02:20:00.000Z', '2026-12-19T02:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 7, 'seed-vote-p7-u6', 1, '2026-12-19T02:20:00.000Z', '2026-12-19T02:20:00.000Z');
INSERT INTO sj_posts (id, category, industry, title, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, views, is_notice, is_hidden, is_seed, created_at, updated_at) VALUES (8, 'money', 'cafe', '임대료 올려달라는 요청... 협상 어떻게 하셨나요', '건물주가 내년부터 임대료를 8% 올리겠다고 하셨어요. 지금도 빠듯한데 말이죠.

계약 만료가 2월이라 협상 여지가 있을 것 같기는 한데, 어떻게 말을 꺼내야 할지 모르겠습니다. 매출이 줄었다는 근거를 들고 가야 할까요?

비슷한 상황 겪으신 분들 조언 부탁드려요.', '카페사장', '118.235', 'seed-ip-8', 'seed-account-disabled', '', 1520, 0, 0, 1, '2026-12-20T00:30:00.000Z', '2026-12-20T00:30:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 8, 'seed-vote-p8-u1', 1, '2026-12-20T00:30:00.000Z', '2026-12-20T00:30:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 8, 'seed-vote-p8-u2', 1, '2026-12-20T00:30:00.000Z', '2026-12-20T00:30:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 8, 'seed-vote-p8-u3', 1, '2026-12-20T00:30:00.000Z', '2026-12-20T00:30:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 8, 'seed-vote-p8-u4', 1, '2026-12-20T00:30:00.000Z', '2026-12-20T00:30:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 8, 'seed-vote-p8-u5', 1, '2026-12-20T00:30:00.000Z', '2026-12-20T00:30:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 8, 'seed-vote-p8-u6', 1, '2026-12-20T00:30:00.000Z', '2026-12-20T00:30:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 8, 'seed-vote-p8-u7', 1, '2026-12-20T00:30:00.000Z', '2026-12-20T00:30:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 8, 'seed-vote-p8-u8', 1, '2026-12-20T00:30:00.000Z', '2026-12-20T00:30:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 8, 'seed-vote-p8-u9', 1, '2026-12-20T00:30:00.000Z', '2026-12-20T00:30:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 8, 'seed-vote-p8-u10', 1, '2026-12-20T00:30:00.000Z', '2026-12-20T00:30:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 8, 'seed-vote-p8-u11', 1, '2026-12-20T00:30:00.000Z', '2026-12-20T00:30:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 8, 'seed-vote-p8-u12', 1, '2026-12-20T00:30:00.000Z', '2026-12-20T00:30:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 8, 'seed-vote-p8-u13', 1, '2026-12-20T00:30:00.000Z', '2026-12-20T00:30:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 8, 'seed-vote-p8-u14', 1, '2026-12-20T00:30:00.000Z', '2026-12-20T00:30:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 8, 'seed-vote-p8-u15', -1, '2026-12-20T00:30:00.000Z', '2026-12-20T00:30:00.000Z');
INSERT INTO sj_posts (id, category, industry, title, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, views, is_notice, is_hidden, is_seed, created_at, updated_at) VALUES (9, 'free', 'food', '배달앱 대신 자체 주문 받아보신 분 후기 공유합니다', '배달앱 수수료가 부담돼서 포장 전용 전화 주문과 네이버 주문을 병행해 봤습니다.

3주 해보니 포장 주문 비중이 15% 정도로 올라갔어요. 단골들은 "전화로 하니까 2천 원 싸다"고 좋아하시고요. 대신 주문 받는 전화 응대가 일이 늘었습니다.

전부 옮기는 건 위험하고, 배달앱은 유지하면서 포장을 늘리는 방향이 맞는 것 같아요. 자체 주문 하시는 분들 꿀팁 있으면 알려주세요.', '분식집', '223.38', 'seed-ip-9', 'seed-account-disabled', '', 2100, 0, 0, 1, '2026-12-19T07:10:00.000Z', '2026-12-19T07:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 9, 'seed-vote-p9-u1', 1, '2026-12-19T07:10:00.000Z', '2026-12-19T07:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 9, 'seed-vote-p9-u2', 1, '2026-12-19T07:10:00.000Z', '2026-12-19T07:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 9, 'seed-vote-p9-u3', 1, '2026-12-19T07:10:00.000Z', '2026-12-19T07:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 9, 'seed-vote-p9-u4', 1, '2026-12-19T07:10:00.000Z', '2026-12-19T07:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 9, 'seed-vote-p9-u5', 1, '2026-12-19T07:10:00.000Z', '2026-12-19T07:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 9, 'seed-vote-p9-u6', 1, '2026-12-19T07:10:00.000Z', '2026-12-19T07:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 9, 'seed-vote-p9-u7', 1, '2026-12-19T07:10:00.000Z', '2026-12-19T07:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 9, 'seed-vote-p9-u8', 1, '2026-12-19T07:10:00.000Z', '2026-12-19T07:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 9, 'seed-vote-p9-u9', 1, '2026-12-19T07:10:00.000Z', '2026-12-19T07:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 9, 'seed-vote-p9-u10', 1, '2026-12-19T07:10:00.000Z', '2026-12-19T07:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 9, 'seed-vote-p9-u11', 1, '2026-12-19T07:10:00.000Z', '2026-12-19T07:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 9, 'seed-vote-p9-u12', 1, '2026-12-19T07:10:00.000Z', '2026-12-19T07:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 9, 'seed-vote-p9-u13', 1, '2026-12-19T07:10:00.000Z', '2026-12-19T07:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 9, 'seed-vote-p9-u14', 1, '2026-12-19T07:10:00.000Z', '2026-12-19T07:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 9, 'seed-vote-p9-u15', 1, '2026-12-19T07:10:00.000Z', '2026-12-19T07:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 9, 'seed-vote-p9-u16', 1, '2026-12-19T07:10:00.000Z', '2026-12-19T07:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 9, 'seed-vote-p9-u17', 1, '2026-12-19T07:10:00.000Z', '2026-12-19T07:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 9, 'seed-vote-p9-u18', 1, '2026-12-19T07:10:00.000Z', '2026-12-19T07:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 9, 'seed-vote-p9-u19', 1, '2026-12-19T07:10:00.000Z', '2026-12-19T07:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 9, 'seed-vote-p9-u20', -1, '2026-12-19T07:10:00.000Z', '2026-12-19T07:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 9, 'seed-vote-p9-u21', -1, '2026-12-19T07:10:00.000Z', '2026-12-19T07:10:00.000Z');
INSERT INTO sj_posts (id, category, industry, title, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, views, is_notice, is_hidden, is_seed, created_at, updated_at) VALUES (10, 'vent', 'beauty', '예약 노쇼 3일 연속... 이제 어떻게 해야 하나', '예약금 없이 받다가 이번 주에만 노쇼를 세 번 당했어요. 한 분은 아예 연락도 안 받으시고요.

미용실 특성상 한 타임 비면 그 시간에 다른 손님 못 받으니 손해가 그대로 이어집니다. 예약금을 받으면 손님이 줄어들까 봐 못 하는 중인데, 다들 어떻게 하세요?', '미용실', '121.134', 'seed-ip-10', 'seed-account-disabled', '', 1120, 0, 0, 1, '2026-12-22T08:30:00.000Z', '2026-12-22T08:30:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 10, 'seed-vote-p10-u1', 1, '2026-12-22T08:30:00.000Z', '2026-12-22T08:30:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 10, 'seed-vote-p10-u2', 1, '2026-12-22T08:30:00.000Z', '2026-12-22T08:30:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 10, 'seed-vote-p10-u3', 1, '2026-12-22T08:30:00.000Z', '2026-12-22T08:30:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 10, 'seed-vote-p10-u4', 1, '2026-12-22T08:30:00.000Z', '2026-12-22T08:30:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 10, 'seed-vote-p10-u5', 1, '2026-12-22T08:30:00.000Z', '2026-12-22T08:30:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 10, 'seed-vote-p10-u6', 1, '2026-12-22T08:30:00.000Z', '2026-12-22T08:30:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 10, 'seed-vote-p10-u7', 1, '2026-12-22T08:30:00.000Z', '2026-12-22T08:30:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 10, 'seed-vote-p10-u8', 1, '2026-12-22T08:30:00.000Z', '2026-12-22T08:30:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 10, 'seed-vote-p10-u9', 1, '2026-12-22T08:30:00.000Z', '2026-12-22T08:30:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 10, 'seed-vote-p10-u10', 1, '2026-12-22T08:30:00.000Z', '2026-12-22T08:30:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 10, 'seed-vote-p10-u11', 1, '2026-12-22T08:30:00.000Z', '2026-12-22T08:30:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 10, 'seed-vote-p10-u12', 1, '2026-12-22T08:30:00.000Z', '2026-12-22T08:30:00.000Z');
INSERT INTO sj_posts (id, category, industry, title, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, views, is_notice, is_hidden, is_seed, created_at, updated_at) VALUES (11, 'staff', 'food', '홀 알바 구인 어디에 하세요?', '요즘 홀 알바 구인이 너무 어려워요. 알바천국에 올려도 지원이 잘 안 오고, 시급을 올려도 금방 그만두시더라고요.

동네 맘카페나 당근에 올려보신 분 계신가요? 어떤 채널이 반응이 좋았는지 공유 부탁드립니다.', '식당', '175.223', 'seed-ip-11', 'seed-account-disabled', '', 640, 0, 0, 1, '2026-12-23T00:40:00.000Z', '2026-12-23T00:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 11, 'seed-vote-p11-u1', 1, '2026-12-23T00:40:00.000Z', '2026-12-23T00:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 11, 'seed-vote-p11-u2', 1, '2026-12-23T00:40:00.000Z', '2026-12-23T00:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 11, 'seed-vote-p11-u3', 1, '2026-12-23T00:40:00.000Z', '2026-12-23T00:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 11, 'seed-vote-p11-u4', 1, '2026-12-23T00:40:00.000Z', '2026-12-23T00:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 11, 'seed-vote-p11-u5', 1, '2026-12-23T00:40:00.000Z', '2026-12-23T00:40:00.000Z');
INSERT INTO sj_posts (id, category, industry, title, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, views, is_notice, is_hidden, is_seed, created_at, updated_at) VALUES (12, 'money', 'retail', '카드 수수료 우대 받으신 분 계신가요', '연 매출 10억 이하 가게는 카드 수수료가 일부 깎이는 제도가 있다고 들었어요. 저희는 연 매출이 안 돼서 해당 안 된다고 하는데, 비슷한 규모 가게들은 어떻게 적용받고 계신가요?

카드사별로 우대 조건이 다르다는데 정리해 주시면 감사하겠습니다.', '소매점', '211.36', 'seed-ip-12', 'seed-account-disabled', '', 540, 0, 0, 1, '2026-12-18T05:50:00.000Z', '2026-12-18T05:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 12, 'seed-vote-p12-u1', 1, '2026-12-18T05:50:00.000Z', '2026-12-18T05:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 12, 'seed-vote-p12-u2', 1, '2026-12-18T05:50:00.000Z', '2026-12-18T05:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 12, 'seed-vote-p12-u3', 1, '2026-12-18T05:50:00.000Z', '2026-12-18T05:50:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 12, 'seed-vote-p12-u4', 1, '2026-12-18T05:50:00.000Z', '2026-12-18T05:50:00.000Z');
INSERT INTO sj_posts (id, category, industry, title, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, views, is_notice, is_hidden, is_seed, created_at, updated_at) VALUES (13, 'tax', 'food', '부가세 신고 때 카드매출 누락 확인하는 방법', '매달 카드사 정산서를 받고 있는데, 신고 때마다 숫자가 조금씩 안 맞아서 스트레스받아요.

카드사 홈페이지에서 조회하는 정산 내역과 POS 매출을 대조하는 팁 있으면 알려주세요. 국세청 홈택스에서도 확인할 수 있다고 하던데 방법을 모르겠네요.', '사장', '223.38', 'seed-ip-13', 'seed-account-disabled', '', 890, 0, 0, 1, '2026-12-22T02:15:00.000Z', '2026-12-22T02:15:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 13, 'seed-vote-p13-u1', 1, '2026-12-22T02:15:00.000Z', '2026-12-22T02:15:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 13, 'seed-vote-p13-u2', 1, '2026-12-22T02:15:00.000Z', '2026-12-22T02:15:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 13, 'seed-vote-p13-u3', 1, '2026-12-22T02:15:00.000Z', '2026-12-22T02:15:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 13, 'seed-vote-p13-u4', 1, '2026-12-22T02:15:00.000Z', '2026-12-22T02:15:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 13, 'seed-vote-p13-u5', 1, '2026-12-22T02:15:00.000Z', '2026-12-22T02:15:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 13, 'seed-vote-p13-u6', 1, '2026-12-22T02:15:00.000Z', '2026-12-22T02:15:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 13, 'seed-vote-p13-u7', 1, '2026-12-22T02:15:00.000Z', '2026-12-22T02:15:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 13, 'seed-vote-p13-u8', -1, '2026-12-22T02:15:00.000Z', '2026-12-22T02:15:00.000Z');
INSERT INTO sj_posts (id, category, industry, title, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, views, is_notice, is_hidden, is_seed, created_at, updated_at) VALUES (14, 'free', 'delivery', '배달앱 리뷰 별점 테러 대처법 공유합니다', '배달 후 별점 1개에 "음식이 식어서 왔다"는 리뷰가 달리면 정말 속상하죠.

저는 리뷰 댓글에 정중하게 "배달 중 식은 것 같아 죄송합니다, 다음 주문 시 보상해 드리겠습니다"라고 남기고 사장님 답글을 다는 편이에요. 그렇게 하니까 주문이 다시 들어오더라고요.

배달앱에 이의 제기하는 기능도 있으니 꼭 확인해 보세요. 별점 기준에 안 맞는 리뷰는 삭제 요청이 가능합니다.', '배달돌이', '106.101', 'seed-ip-14', 'seed-account-disabled', '', 1330, 0, 0, 1, '2026-12-21T11:10:00.000Z', '2026-12-21T11:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 14, 'seed-vote-p14-u1', 1, '2026-12-21T11:10:00.000Z', '2026-12-21T11:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 14, 'seed-vote-p14-u2', 1, '2026-12-21T11:10:00.000Z', '2026-12-21T11:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 14, 'seed-vote-p14-u3', 1, '2026-12-21T11:10:00.000Z', '2026-12-21T11:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 14, 'seed-vote-p14-u4', 1, '2026-12-21T11:10:00.000Z', '2026-12-21T11:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 14, 'seed-vote-p14-u5', 1, '2026-12-21T11:10:00.000Z', '2026-12-21T11:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 14, 'seed-vote-p14-u6', 1, '2026-12-21T11:10:00.000Z', '2026-12-21T11:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 14, 'seed-vote-p14-u7', 1, '2026-12-21T11:10:00.000Z', '2026-12-21T11:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 14, 'seed-vote-p14-u8', 1, '2026-12-21T11:10:00.000Z', '2026-12-21T11:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 14, 'seed-vote-p14-u9', 1, '2026-12-21T11:10:00.000Z', '2026-12-21T11:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 14, 'seed-vote-p14-u10', 1, '2026-12-21T11:10:00.000Z', '2026-12-21T11:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 14, 'seed-vote-p14-u11', -1, '2026-12-21T11:10:00.000Z', '2026-12-21T11:10:00.000Z');
INSERT INTO sj_posts (id, category, industry, title, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, views, is_notice, is_hidden, is_seed, created_at, updated_at) VALUES (15, 'vent', 'cafe', '겨울 비수기 매출 반토막... 다들 버티는 중인가요', '여름에는 테이크아웃이 잘 나가서 괜찮았는데, 요즘은 하루 매출이 반 토막이에요.

난방비는 오르고 손님은 안 오고... 배달·포장 메뉴를 늘려볼까 고민 중입니다. 겨울에 매출 방어하시는 방법 있으면 공유해 주세요.', '카페', '121.134', 'seed-ip-15', 'seed-account-disabled', '', 1450, 0, 0, 1, '2026-12-18T08:40:00.000Z', '2026-12-18T08:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 15, 'seed-vote-p15-u1', 1, '2026-12-18T08:40:00.000Z', '2026-12-18T08:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 15, 'seed-vote-p15-u2', 1, '2026-12-18T08:40:00.000Z', '2026-12-18T08:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 15, 'seed-vote-p15-u3', 1, '2026-12-18T08:40:00.000Z', '2026-12-18T08:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 15, 'seed-vote-p15-u4', 1, '2026-12-18T08:40:00.000Z', '2026-12-18T08:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 15, 'seed-vote-p15-u5', 1, '2026-12-18T08:40:00.000Z', '2026-12-18T08:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 15, 'seed-vote-p15-u6', 1, '2026-12-18T08:40:00.000Z', '2026-12-18T08:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 15, 'seed-vote-p15-u7', 1, '2026-12-18T08:40:00.000Z', '2026-12-18T08:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 15, 'seed-vote-p15-u8', 1, '2026-12-18T08:40:00.000Z', '2026-12-18T08:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 15, 'seed-vote-p15-u9', 1, '2026-12-18T08:40:00.000Z', '2026-12-18T08:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 15, 'seed-vote-p15-u10', 1, '2026-12-18T08:40:00.000Z', '2026-12-18T08:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 15, 'seed-vote-p15-u11', 1, '2026-12-18T08:40:00.000Z', '2026-12-18T08:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 15, 'seed-vote-p15-u12', 1, '2026-12-18T08:40:00.000Z', '2026-12-18T08:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 15, 'seed-vote-p15-u13', 1, '2026-12-18T08:40:00.000Z', '2026-12-18T08:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 15, 'seed-vote-p15-u14', 1, '2026-12-18T08:40:00.000Z', '2026-12-18T08:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 15, 'seed-vote-p15-u15', 1, '2026-12-18T08:40:00.000Z', '2026-12-18T08:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 15, 'seed-vote-p15-u16', -1, '2026-12-18T08:40:00.000Z', '2026-12-18T08:40:00.000Z');
INSERT INTO sj_posts (id, category, industry, title, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, views, is_notice, is_hidden, is_seed, created_at, updated_at) VALUES (16, 'tax', 'beauty', '1인 사업자 부가세·종합소득세 준비물 정리해 봤어요', '혼자 미용실 운영하면서 세금 준비가 제일 막막해서 직접 정리해 봤습니다.

• 부가세: 카드매출·현금영수증·세금계산서 합계, 매입 세금계산서
• 종합소득세: 장부(간편장부) 또는 추계 신고 서류, 경비 증빙
• 그 외: 4대보험 납부 내역, 임대료·공과금 증빙

틀린 부분 있으면 알려주세요. 다들 세무사 비용 얼마 정도 내고 계세요?', '원장', '211.246', 'seed-ip-16', 'seed-account-disabled', '', 710, 0, 0, 1, '2026-12-19T06:20:00.000Z', '2026-12-19T06:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 16, 'seed-vote-p16-u1', 1, '2026-12-19T06:20:00.000Z', '2026-12-19T06:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 16, 'seed-vote-p16-u2', 1, '2026-12-19T06:20:00.000Z', '2026-12-19T06:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 16, 'seed-vote-p16-u3', 1, '2026-12-19T06:20:00.000Z', '2026-12-19T06:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 16, 'seed-vote-p16-u4', 1, '2026-12-19T06:20:00.000Z', '2026-12-19T06:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 16, 'seed-vote-p16-u5', 1, '2026-12-19T06:20:00.000Z', '2026-12-19T06:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 16, 'seed-vote-p16-u6', 1, '2026-12-19T06:20:00.000Z', '2026-12-19T06:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 16, 'seed-vote-p16-u7', 1, '2026-12-19T06:20:00.000Z', '2026-12-19T06:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 16, 'seed-vote-p16-u8', 1, '2026-12-19T06:20:00.000Z', '2026-12-19T06:20:00.000Z');
INSERT INTO sj_posts (id, category, industry, title, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, views, is_notice, is_hidden, is_seed, created_at, updated_at) VALUES (17, 'staff', 'retail', '주휴수당·최저시급 계산 공유합니다', '알바 급여 계산할 때 헷갈리는 주휴수당, 제가 쓰는 방법입니다.

1. 주 15시간 이상 일하면 주휴수당 대상
2. 주휴수당 = (1주 근무시간 ÷ 40시간) × 8시간 × 시급 (40시간 미만일 때)
3. 예: 주 16시간, 시급 10,030원 → 1.6시간 × 10,030원 = 16,048원

제 계산이 맞는지 한 번 봐 주시고, 2027년 최저시급도 아시는 분 알려주세요.', '매장', '39.7', 'seed-ip-17', 'seed-account-disabled', '', 880, 0, 0, 1, '2026-12-20T05:05:00.000Z', '2026-12-20T05:05:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 17, 'seed-vote-p17-u1', 1, '2026-12-20T05:05:00.000Z', '2026-12-20T05:05:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 17, 'seed-vote-p17-u2', 1, '2026-12-20T05:05:00.000Z', '2026-12-20T05:05:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 17, 'seed-vote-p17-u3', 1, '2026-12-20T05:05:00.000Z', '2026-12-20T05:05:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 17, 'seed-vote-p17-u4', 1, '2026-12-20T05:05:00.000Z', '2026-12-20T05:05:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 17, 'seed-vote-p17-u5', 1, '2026-12-20T05:05:00.000Z', '2026-12-20T05:05:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 17, 'seed-vote-p17-u6', 1, '2026-12-20T05:05:00.000Z', '2026-12-20T05:05:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 17, 'seed-vote-p17-u7', 1, '2026-12-20T05:05:00.000Z', '2026-12-20T05:05:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 17, 'seed-vote-p17-u8', 1, '2026-12-20T05:05:00.000Z', '2026-12-20T05:05:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 17, 'seed-vote-p17-u9', 1, '2026-12-20T05:05:00.000Z', '2026-12-20T05:05:00.000Z');
INSERT INTO sj_posts (id, category, industry, title, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, views, is_notice, is_hidden, is_seed, created_at, updated_at) VALUES (18, 'free', 'food', '겨울 메뉴 준비 (어묵·우동) 단가 고민', '겨울에 어묵이랑 우동을 추가하려고 하는데, 재료 단가가 올라서 얼마에 팔아야 할지 고민이에요.

어묵 3개에 1,500원, 우동 한 그릇 4,000원 정도 생각 중입니다. 너무 싸게 파는 건지, 손님이 받아들일지 걱정되네요. 동네 분식집 가격대가 어느 정도인지 알려주시면 감사하겠습니다.', '분식', '175.223', 'seed-ip-18', 'seed-account-disabled', '', 620, 0, 0, 1, '2026-12-21T23:05:00.000Z', '2026-12-21T23:05:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 18, 'seed-vote-p18-u1', 1, '2026-12-21T23:05:00.000Z', '2026-12-21T23:05:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 18, 'seed-vote-p18-u2', 1, '2026-12-21T23:05:00.000Z', '2026-12-21T23:05:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 18, 'seed-vote-p18-u3', 1, '2026-12-21T23:05:00.000Z', '2026-12-21T23:05:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 18, 'seed-vote-p18-u4', 1, '2026-12-21T23:05:00.000Z', '2026-12-21T23:05:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 18, 'seed-vote-p18-u5', 1, '2026-12-21T23:05:00.000Z', '2026-12-21T23:05:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 18, 'seed-vote-p18-u6', 1, '2026-12-21T23:05:00.000Z', '2026-12-21T23:05:00.000Z');
INSERT INTO sj_posts (id, category, industry, title, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, views, is_notice, is_hidden, is_seed, created_at, updated_at) VALUES (19, 'money', 'service', '세금계산서·현금영수증 발행 자주 깜빡합니다', '서비스업 하는데, 법인 거래가 아니면 현금영수증 발행을 자주 깜빡하네요.

나중에 가산세 나올까 봐 걱정입니다. 현금영수증 의무 발행 기준이 뭔지, 그리고 가게에서 발행하는 방법을 쉽게 설명해 주시면 감사하겠습니다.', '서비스업', '106.101', 'seed-ip-19', 'seed-account-disabled', '', 480, 0, 0, 1, '2026-12-23T02:05:00.000Z', '2026-12-23T02:05:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 19, 'seed-vote-p19-u1', 1, '2026-12-23T02:05:00.000Z', '2026-12-23T02:05:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 19, 'seed-vote-p19-u2', 1, '2026-12-23T02:05:00.000Z', '2026-12-23T02:05:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('post', 19, 'seed-vote-p19-u3', 1, '2026-12-23T02:05:00.000Z', '2026-12-23T02:05:00.000Z');
INSERT INTO sj_comments (id, post_id, parent_id, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, is_hidden, is_seed, created_at, updated_at) VALUES (1, 2, NULL, '저도 비슷해요. 배달 비중 줄이려고 포장 전용 메뉴 만들어서 앱에 띄우니 그나마 좀 나아지더라고요.', '치킨집', '175.223', 'seed-ip-c1', 'seed-account-disabled', '', 0, 1, '2026-12-22T00:31:00.000Z', '2026-12-22T00:31:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 1, 'seed-vote-c1-u1', 1, '2026-12-22T00:31:00.000Z', '2026-12-22T00:31:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 1, 'seed-vote-c1-u2', 1, '2026-12-22T00:31:00.000Z', '2026-12-22T00:31:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 1, 'seed-vote-c1-u3', 1, '2026-12-22T00:31:00.000Z', '2026-12-22T00:31:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 1, 'seed-vote-c1-u4', 1, '2026-12-22T00:31:00.000Z', '2026-12-22T00:31:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 1, 'seed-vote-c1-u5', 1, '2026-12-22T00:31:00.000Z', '2026-12-22T00:31:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 1, 'seed-vote-c1-u6', 1, '2026-12-22T00:31:00.000Z', '2026-12-22T00:31:00.000Z');
INSERT INTO sj_comments (id, post_id, parent_id, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, is_hidden, is_seed, created_at, updated_at) VALUES (2, 2, 1, '포장 메뉴를 앱에 어떻게 띄우는 게 좋을까요? 방법 부탁드립니다.', '배달만', '121.134', 'seed-ip-c2', 'seed-account-disabled', '', 0, 1, '2026-12-22T00:44:00.000Z', '2026-12-22T00:44:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 2, 'seed-vote-c2-u1', 1, '2026-12-22T00:44:00.000Z', '2026-12-22T00:44:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 2, 'seed-vote-c2-u2', 1, '2026-12-22T00:44:00.000Z', '2026-12-22T00:44:00.000Z');
INSERT INTO sj_comments (id, post_id, parent_id, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, is_hidden, is_seed, created_at, updated_at) VALUES (3, 2, 2, '배달앱에 포장 주문 항목이 따로 있어요. 거기에 같은 메뉴를 1,000원 낮게 올리면 됩니다.', '치킨집', '175.223', 'seed-ip-c3', 'seed-account-disabled', '', 0, 1, '2026-12-22T00:52:00.000Z', '2026-12-22T00:52:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 3, 'seed-vote-c3-u1', 1, '2026-12-22T00:52:00.000Z', '2026-12-22T00:52:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 3, 'seed-vote-c3-u2', 1, '2026-12-22T00:52:00.000Z', '2026-12-22T00:52:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 3, 'seed-vote-c3-u3', 1, '2026-12-22T00:52:00.000Z', '2026-12-22T00:52:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 3, 'seed-vote-c3-u4', 1, '2026-12-22T00:52:00.000Z', '2026-12-22T00:52:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 3, 'seed-vote-c3-u5', 1, '2026-12-22T00:52:00.000Z', '2026-12-22T00:52:00.000Z');
INSERT INTO sj_comments (id, post_id, parent_id, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, is_hidden, is_seed, created_at, updated_at) VALUES (4, 2, NULL, '우리 동네도 다 똑같네요... 수수료 내고 광고비까지 내면 남는 게 없어요.', 'ㅇㅇ', '211.36', 'seed-ip-c4', 'seed-account-disabled', '', 0, 1, '2026-12-22T01:15:00.000Z', '2026-12-22T01:15:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 4, 'seed-vote-c4-u1', 1, '2026-12-22T01:15:00.000Z', '2026-12-22T01:15:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 4, 'seed-vote-c4-u2', 1, '2026-12-22T01:15:00.000Z', '2026-12-22T01:15:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 4, 'seed-vote-c4-u3', 1, '2026-12-22T01:15:00.000Z', '2026-12-22T01:15:00.000Z');
INSERT INTO sj_comments (id, post_id, parent_id, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, is_hidden, is_seed, created_at, updated_at) VALUES (5, 2, NULL, '배달은 인테리어 비용이라고 생각하고 비중을 50% 아래로 줄였습니다.', '분식사장', '223.38', 'seed-ip-c5', 'seed-account-disabled', '', 0, 1, '2026-12-22T03:02:00.000Z', '2026-12-22T03:02:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 5, 'seed-vote-c5-u1', 1, '2026-12-22T03:02:00.000Z', '2026-12-22T03:02:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 5, 'seed-vote-c5-u2', 1, '2026-12-22T03:02:00.000Z', '2026-12-22T03:02:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 5, 'seed-vote-c5-u3', 1, '2026-12-22T03:02:00.000Z', '2026-12-22T03:02:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 5, 'seed-vote-c5-u4', 1, '2026-12-22T03:02:00.000Z', '2026-12-22T03:02:00.000Z');
INSERT INTO sj_comments (id, post_id, parent_id, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, is_hidden, is_seed, created_at, updated_at) VALUES (6, 3, NULL, '광고비 21만 원이면 잘 쓴 편이네요. 저는 40만 원 넘게 나가요 ㅠㅠ', '카페사장', '118.235', 'seed-ip-c6', 'seed-account-disabled', '', 0, 1, '2026-12-22T05:48:00.000Z', '2026-12-22T05:48:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 6, 'seed-vote-c6-u1', 1, '2026-12-22T05:48:00.000Z', '2026-12-22T05:48:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 6, 'seed-vote-c6-u2', 1, '2026-12-22T05:48:00.000Z', '2026-12-22T05:48:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 6, 'seed-vote-c6-u3', 1, '2026-12-22T05:48:00.000Z', '2026-12-22T05:48:00.000Z');
INSERT INTO sj_comments (id, post_id, parent_id, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, is_hidden, is_seed, created_at, updated_at) VALUES (7, 3, NULL, '중개 수수료 11.5%면 꽤 낮은 거 아닌가요? 저희는 12% 넘어요.', '소매점', '211.36', 'seed-ip-c7', 'seed-account-disabled', '', 0, 1, '2026-12-22T06:10:00.000Z', '2026-12-22T06:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 7, 'seed-vote-c7-u1', 1, '2026-12-22T06:10:00.000Z', '2026-12-22T06:10:00.000Z');
INSERT INTO sj_comments (id, post_id, parent_id, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, is_hidden, is_seed, created_at, updated_at) VALUES (8, 3, 7, '업종마다 다른 것 같아요. 저는 오래돼서 조금 낮게 받는 것 같습니다.', '치킨집', '175.223', 'seed-ip-c8', 'seed-account-disabled', '', 0, 1, '2026-12-22T06:24:00.000Z', '2026-12-22T06:24:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 8, 'seed-vote-c8-u1', 1, '2026-12-22T06:24:00.000Z', '2026-12-22T06:24:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 8, 'seed-vote-c8-u2', 1, '2026-12-22T06:24:00.000Z', '2026-12-22T06:24:00.000Z');
INSERT INTO sj_comments (id, post_id, parent_id, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, is_hidden, is_seed, created_at, updated_at) VALUES (9, 3, NULL, '정산서 이렇게 정리해 두시니 보기 좋네요. 저도 양식 좀 배우고 싶습니다.', 'ㅇㅇ', '121.134', 'seed-ip-c9', 'seed-account-disabled', '', 0, 1, '2026-12-22T08:05:00.000Z', '2026-12-22T08:05:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 9, 'seed-vote-c9-u1', 1, '2026-12-22T08:05:00.000Z', '2026-12-22T08:05:00.000Z');
INSERT INTO sj_comments (id, post_id, parent_id, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, is_hidden, is_seed, created_at, updated_at) VALUES (10, 5, NULL, '주 15시간 이상이면 주휴수당 대상 맞아요. 2일 8시간이면 16시간이라 2.4시간 맞습니다.', '식당', '175.223', 'seed-ip-c10', 'seed-account-disabled', '', 0, 1, '2026-12-21T07:03:00.000Z', '2026-12-21T07:03:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 10, 'seed-vote-c10-u1', 1, '2026-12-21T07:03:00.000Z', '2026-12-21T07:03:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 10, 'seed-vote-c10-u2', 1, '2026-12-21T07:03:00.000Z', '2026-12-21T07:03:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 10, 'seed-vote-c10-u3', 1, '2026-12-21T07:03:00.000Z', '2026-12-21T07:03:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 10, 'seed-vote-c10-u4', 1, '2026-12-21T07:03:00.000Z', '2026-12-21T07:03:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 10, 'seed-vote-c10-u5', 1, '2026-12-21T07:03:00.000Z', '2026-12-21T07:03:00.000Z');
INSERT INTO sj_comments (id, post_id, parent_id, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, is_hidden, is_seed, created_at, updated_at) VALUES (11, 5, 10, '감사합니다! 지난달 것도 같이 정산해 드릴까 고민 중이에요.', '카페사장', '118.235', 'seed-ip-c11', 'seed-account-disabled', '', 0, 1, '2026-12-21T07:20:00.000Z', '2026-12-21T07:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 11, 'seed-vote-c11-u1', 1, '2026-12-21T07:20:00.000Z', '2026-12-21T07:20:00.000Z');
INSERT INTO sj_comments (id, post_id, parent_id, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, is_hidden, is_seed, created_at, updated_at) VALUES (12, 5, NULL, '급여명세서에 주휴수당 따로 적어 주면 나중에 분쟁이 없더라고요.', '편의점', '39.7', 'seed-ip-c12', 'seed-account-disabled', '', 0, 1, '2026-12-21T09:02:00.000Z', '2026-12-21T09:02:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 12, 'seed-vote-c12-u1', 1, '2026-12-21T09:02:00.000Z', '2026-12-21T09:02:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 12, 'seed-vote-c12-u2', 1, '2026-12-21T09:02:00.000Z', '2026-12-21T09:02:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 12, 'seed-vote-c12-u3', 1, '2026-12-21T09:02:00.000Z', '2026-12-21T09:02:00.000Z');
INSERT INTO sj_comments (id, post_id, parent_id, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, is_hidden, is_seed, created_at, updated_at) VALUES (13, 6, NULL, '힘내세요... 손님 상대 일이 제일 어렵죠.', '소매점', '211.36', 'seed-ip-c13', 'seed-account-disabled', '', 0, 1, '2026-12-20T10:12:00.000Z', '2026-12-20T10:12:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 13, 'seed-vote-c13-u1', 1, '2026-12-20T10:12:00.000Z', '2026-12-20T10:12:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 13, 'seed-vote-c13-u2', 1, '2026-12-20T10:12:00.000Z', '2026-12-20T10:12:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 13, 'seed-vote-c13-u3', 1, '2026-12-20T10:12:00.000Z', '2026-12-20T10:12:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 13, 'seed-vote-c13-u4', 1, '2026-12-20T10:12:00.000Z', '2026-12-20T10:12:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 13, 'seed-vote-c13-u5', 1, '2026-12-20T10:12:00.000Z', '2026-12-20T10:12:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 13, 'seed-vote-c13-u6', 1, '2026-12-20T10:12:00.000Z', '2026-12-20T10:12:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 13, 'seed-vote-c13-u7', 1, '2026-12-20T10:12:00.000Z', '2026-12-20T10:12:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 13, 'seed-vote-c13-u8', 1, '2026-12-20T10:12:00.000Z', '2026-12-20T10:12:00.000Z');
INSERT INTO sj_comments (id, post_id, parent_id, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, is_hidden, is_seed, created_at, updated_at) VALUES (14, 6, NULL, '저는 CCTV 꼭 켜 둡니다. 손님이 많지 않아도 증빙이 되니까요.', '미용실', '121.134', 'seed-ip-c14', 'seed-account-disabled', '', 0, 1, '2026-12-20T10:40:00.000Z', '2026-12-20T10:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 14, 'seed-vote-c14-u1', 1, '2026-12-20T10:40:00.000Z', '2026-12-20T10:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 14, 'seed-vote-c14-u2', 1, '2026-12-20T10:40:00.000Z', '2026-12-20T10:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 14, 'seed-vote-c14-u3', 1, '2026-12-20T10:40:00.000Z', '2026-12-20T10:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 14, 'seed-vote-c14-u4', 1, '2026-12-20T10:40:00.000Z', '2026-12-20T10:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 14, 'seed-vote-c14-u5', 1, '2026-12-20T10:40:00.000Z', '2026-12-20T10:40:00.000Z');
INSERT INTO sj_comments (id, post_id, parent_id, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, is_hidden, is_seed, created_at, updated_at) VALUES (15, 6, NULL, '정말 수고 많으셨어요. 가게 문 닫고 좋아하는 음악이나 들으세요 ㅎㅎ', '분식집', '223.38', 'seed-ip-c15', 'seed-account-disabled', '', 0, 1, '2026-12-20T11:05:00.000Z', '2026-12-20T11:05:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 15, 'seed-vote-c15-u1', 1, '2026-12-20T11:05:00.000Z', '2026-12-20T11:05:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 15, 'seed-vote-c15-u2', 1, '2026-12-20T11:05:00.000Z', '2026-12-20T11:05:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 15, 'seed-vote-c15-u3', 1, '2026-12-20T11:05:00.000Z', '2026-12-20T11:05:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 15, 'seed-vote-c15-u4', 1, '2026-12-20T11:05:00.000Z', '2026-12-20T11:05:00.000Z');
INSERT INTO sj_comments (id, post_id, parent_id, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, is_hidden, is_seed, created_at, updated_at) VALUES (16, 6, 15, '다들 따뜻한 말씀 감사합니다. 덕분에 좀 나아지네요.', '동네가게', '39.7', 'seed-ip-c16', 'seed-account-disabled', '', 0, 1, '2026-12-20T11:31:00.000Z', '2026-12-20T11:31:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 16, 'seed-vote-c16-u1', 1, '2026-12-20T11:31:00.000Z', '2026-12-20T11:31:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 16, 'seed-vote-c16-u2', 1, '2026-12-20T11:31:00.000Z', '2026-12-20T11:31:00.000Z');
INSERT INTO sj_comments (id, post_id, parent_id, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, is_hidden, is_seed, created_at, updated_at) VALUES (17, 6, NULL, '카드 취소 세 번이면 카드사에 문의해 보시는 게 맞아요. 억울한 일 겪고 고생 많으셨습니다.', '카페', '121.134', 'seed-ip-c17', 'seed-account-disabled', '', 0, 1, '2026-12-20T12:10:00.000Z', '2026-12-20T12:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 17, 'seed-vote-c17-u1', 1, '2026-12-20T12:10:00.000Z', '2026-12-20T12:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 17, 'seed-vote-c17-u2', 1, '2026-12-20T12:10:00.000Z', '2026-12-20T12:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 17, 'seed-vote-c17-u3', 1, '2026-12-20T12:10:00.000Z', '2026-12-20T12:10:00.000Z');
INSERT INTO sj_comments (id, post_id, parent_id, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, is_hidden, is_seed, created_at, updated_at) VALUES (18, 8, NULL, '매출 감소 자료 들고 가서 3%로 맞춘 경우 있어요.', '식당', '175.223', 'seed-ip-c18', 'seed-account-disabled', '', 0, 1, '2026-12-20T01:01:00.000Z', '2026-12-20T01:01:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 18, 'seed-vote-c18-u1', 1, '2026-12-20T01:01:00.000Z', '2026-12-20T01:01:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 18, 'seed-vote-c18-u2', 1, '2026-12-20T01:01:00.000Z', '2026-12-20T01:01:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 18, 'seed-vote-c18-u3', 1, '2026-12-20T01:01:00.000Z', '2026-12-20T01:01:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 18, 'seed-vote-c18-u4', 1, '2026-12-20T01:01:00.000Z', '2026-12-20T01:01:00.000Z');
INSERT INTO sj_comments (id, post_id, parent_id, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, is_hidden, is_seed, created_at, updated_at) VALUES (19, 8, NULL, '상가임대차보호법으로 조정 요구할 수 있는 제도가 있어요. 찾아보세요.', 'ㅇㅇ', '106.101', 'seed-ip-c19', 'seed-account-disabled', '', 0, 1, '2026-12-20T01:45:00.000Z', '2026-12-20T01:45:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 19, 'seed-vote-c19-u1', 1, '2026-12-20T01:45:00.000Z', '2026-12-20T01:45:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 19, 'seed-vote-c19-u2', 1, '2026-12-20T01:45:00.000Z', '2026-12-20T01:45:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 19, 'seed-vote-c19-u3', 1, '2026-12-20T01:45:00.000Z', '2026-12-20T01:45:00.000Z');
INSERT INTO sj_comments (id, post_id, parent_id, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, is_hidden, is_seed, created_at, updated_at) VALUES (20, 9, NULL, '전화 주문은 응대가 일이라 힘들지만 단골이 늘어요.', '치킨집', '175.223', 'seed-ip-c20', 'seed-account-disabled', '', 0, 1, '2026-12-19T08:02:00.000Z', '2026-12-19T08:02:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 20, 'seed-vote-c20-u1', 1, '2026-12-19T08:02:00.000Z', '2026-12-19T08:02:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 20, 'seed-vote-c20-u2', 1, '2026-12-19T08:02:00.000Z', '2026-12-19T08:02:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 20, 'seed-vote-c20-u3', 1, '2026-12-19T08:02:00.000Z', '2026-12-19T08:02:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 20, 'seed-vote-c20-u4', 1, '2026-12-19T08:02:00.000Z', '2026-12-19T08:02:00.000Z');
INSERT INTO sj_comments (id, post_id, parent_id, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, is_hidden, is_seed, created_at, updated_at) VALUES (21, 9, NULL, '포장 비중 15%면 꽤 선방한 것 같네요. 저도 시도해 봐야겠어요.', '배달만', '121.134', 'seed-ip-c21', 'seed-account-disabled', '', 0, 1, '2026-12-19T09:20:00.000Z', '2026-12-19T09:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 21, 'seed-vote-c21-u1', 1, '2026-12-19T09:20:00.000Z', '2026-12-19T09:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 21, 'seed-vote-c21-u2', 1, '2026-12-19T09:20:00.000Z', '2026-12-19T09:20:00.000Z');
INSERT INTO sj_comments (id, post_id, parent_id, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, is_hidden, is_seed, created_at, updated_at) VALUES (22, 10, NULL, '예약금 1만 원 받아보세요. 그만큼 손님이 줄더라도 노쇼는 확 줄어요.', '카페사장', '118.235', 'seed-ip-c22', 'seed-account-disabled', '', 0, 1, '2026-12-22T09:02:00.000Z', '2026-12-22T09:02:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 22, 'seed-vote-c22-u1', 1, '2026-12-22T09:02:00.000Z', '2026-12-22T09:02:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 22, 'seed-vote-c22-u2', 1, '2026-12-22T09:02:00.000Z', '2026-12-22T09:02:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 22, 'seed-vote-c22-u3', 1, '2026-12-22T09:02:00.000Z', '2026-12-22T09:02:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 22, 'seed-vote-c22-u4', 1, '2026-12-22T09:02:00.000Z', '2026-12-22T09:02:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 22, 'seed-vote-c22-u5', 1, '2026-12-22T09:02:00.000Z', '2026-12-22T09:02:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 22, 'seed-vote-c22-u6', 1, '2026-12-22T09:02:00.000Z', '2026-12-22T09:02:00.000Z');
INSERT INTO sj_comments (id, post_id, parent_id, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, is_hidden, is_seed, created_at, updated_at) VALUES (23, 10, NULL, '금액이 큰 시술은 예약금이 답이에요.', 'ㅇㅇ', '211.246', 'seed-ip-c23', 'seed-account-disabled', '', 0, 1, '2026-12-22T10:15:00.000Z', '2026-12-22T10:15:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 23, 'seed-vote-c23-u1', 1, '2026-12-22T10:15:00.000Z', '2026-12-22T10:15:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 23, 'seed-vote-c23-u2', 1, '2026-12-22T10:15:00.000Z', '2026-12-22T10:15:00.000Z');
INSERT INTO sj_comments (id, post_id, parent_id, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, is_hidden, is_seed, created_at, updated_at) VALUES (24, 14, NULL, '저도 사장님 답글 다는데 반응이 좋더라고요.', '분식집', '223.38', 'seed-ip-c24', 'seed-account-disabled', '', 0, 1, '2026-12-21T11:40:00.000Z', '2026-12-21T11:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 24, 'seed-vote-c24-u1', 1, '2026-12-21T11:40:00.000Z', '2026-12-21T11:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 24, 'seed-vote-c24-u2', 1, '2026-12-21T11:40:00.000Z', '2026-12-21T11:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 24, 'seed-vote-c24-u3', 1, '2026-12-21T11:40:00.000Z', '2026-12-21T11:40:00.000Z');
INSERT INTO sj_comments (id, post_id, parent_id, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, is_hidden, is_seed, created_at, updated_at) VALUES (25, 14, NULL, '별점 삭제 요청은 배달앱 고객센터 앱으로 하면 됩니다.', '배달앱', '121.134', 'seed-ip-c25', 'seed-account-disabled', '', 0, 1, '2026-12-21T12:05:00.000Z', '2026-12-21T12:05:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 25, 'seed-vote-c25-u1', 1, '2026-12-21T12:05:00.000Z', '2026-12-21T12:05:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 25, 'seed-vote-c25-u2', 1, '2026-12-21T12:05:00.000Z', '2026-12-21T12:05:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 25, 'seed-vote-c25-u3', 1, '2026-12-21T12:05:00.000Z', '2026-12-21T12:05:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 25, 'seed-vote-c25-u4', 1, '2026-12-21T12:05:00.000Z', '2026-12-21T12:05:00.000Z');
INSERT INTO sj_comments (id, post_id, parent_id, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, is_hidden, is_seed, created_at, updated_at) VALUES (26, 15, NULL, '따뜻한 국물 메뉴 하나 추가하면 잘 나가요.', '식당', '175.223', 'seed-ip-c26', 'seed-account-disabled', '', 0, 1, '2026-12-18T09:20:00.000Z', '2026-12-18T09:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 26, 'seed-vote-c26-u1', 1, '2026-12-18T09:20:00.000Z', '2026-12-18T09:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 26, 'seed-vote-c26-u2', 1, '2026-12-18T09:20:00.000Z', '2026-12-18T09:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 26, 'seed-vote-c26-u3', 1, '2026-12-18T09:20:00.000Z', '2026-12-18T09:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 26, 'seed-vote-c26-u4', 1, '2026-12-18T09:20:00.000Z', '2026-12-18T09:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 26, 'seed-vote-c26-u5', 1, '2026-12-18T09:20:00.000Z', '2026-12-18T09:20:00.000Z');
INSERT INTO sj_comments (id, post_id, parent_id, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, is_hidden, is_seed, created_at, updated_at) VALUES (27, 15, NULL, '포장 할인 주말 쿠폰으로 겨울 매출 조금 방어했습니다.', '소매점', '211.36', 'seed-ip-c27', 'seed-account-disabled', '', 0, 1, '2026-12-18T10:05:00.000Z', '2026-12-18T10:05:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 27, 'seed-vote-c27-u1', 1, '2026-12-18T10:05:00.000Z', '2026-12-18T10:05:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 27, 'seed-vote-c27-u2', 1, '2026-12-18T10:05:00.000Z', '2026-12-18T10:05:00.000Z');
INSERT INTO sj_comments (id, post_id, parent_id, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, is_hidden, is_seed, created_at, updated_at) VALUES (28, 17, NULL, '2027년 최저시급은 시간당 10,320원으로 결정됐다고 들었어요.', '카페사장', '118.235', 'seed-ip-c28', 'seed-account-disabled', '', 0, 1, '2026-12-20T05:30:00.000Z', '2026-12-20T05:30:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 28, 'seed-vote-c28-u1', 1, '2026-12-20T05:30:00.000Z', '2026-12-20T05:30:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 28, 'seed-vote-c28-u2', 1, '2026-12-20T05:30:00.000Z', '2026-12-20T05:30:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 28, 'seed-vote-c28-u3', 1, '2026-12-20T05:30:00.000Z', '2026-12-20T05:30:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 28, 'seed-vote-c28-u4', 1, '2026-12-20T05:30:00.000Z', '2026-12-20T05:30:00.000Z');
INSERT INTO sj_comments (id, post_id, parent_id, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, is_hidden, is_seed, created_at, updated_at) VALUES (29, 17, NULL, '계산식 맞아요. 40시간 미만은 그 비율로 계산하는 게 맞습니다.', '식당', '175.223', 'seed-ip-c29', 'seed-account-disabled', '', 0, 1, '2026-12-20T06:12:00.000Z', '2026-12-20T06:12:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 29, 'seed-vote-c29-u1', 1, '2026-12-20T06:12:00.000Z', '2026-12-20T06:12:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 29, 'seed-vote-c29-u2', 1, '2026-12-20T06:12:00.000Z', '2026-12-20T06:12:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 29, 'seed-vote-c29-u3', 1, '2026-12-20T06:12:00.000Z', '2026-12-20T06:12:00.000Z');
INSERT INTO sj_comments (id, post_id, parent_id, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, is_hidden, is_seed, created_at, updated_at) VALUES (30, 4, NULL, '매달 카드사 정산서 PDF 저장해 두고 엑셀로 대조해요.', '소매점', '211.36', 'seed-ip-c30', 'seed-account-disabled', '', 0, 1, '2026-12-21T01:52:00.000Z', '2026-12-21T01:52:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 30, 'seed-vote-c30-u1', 1, '2026-12-21T01:52:00.000Z', '2026-12-21T01:52:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 30, 'seed-vote-c30-u2', 1, '2026-12-21T01:52:00.000Z', '2026-12-21T01:52:00.000Z');
INSERT INTO sj_comments (id, post_id, parent_id, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, is_hidden, is_seed, created_at, updated_at) VALUES (31, 4, NULL, '특별히 빠지는 건 없어요. POS 마감 때 카드사별로 합계 뽑아 두면 편합니다.', '식당', '175.223', 'seed-ip-c31', 'seed-account-disabled', '', 0, 1, '2026-12-21T02:15:00.000Z', '2026-12-21T02:15:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 31, 'seed-vote-c31-u1', 1, '2026-12-21T02:15:00.000Z', '2026-12-21T02:15:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 31, 'seed-vote-c31-u2', 1, '2026-12-21T02:15:00.000Z', '2026-12-21T02:15:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 31, 'seed-vote-c31-u3', 1, '2026-12-21T02:15:00.000Z', '2026-12-21T02:15:00.000Z');
INSERT INTO sj_comments (id, post_id, parent_id, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, is_hidden, is_seed, created_at, updated_at) VALUES (32, 4, 31, '감사합니다! POS 합계를 매달 뽑아 둬야겠네요.', '김밥집', '211.246', 'seed-ip-c32', 'seed-account-disabled', '', 0, 1, '2026-12-21T02:31:00.000Z', '2026-12-21T02:31:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 32, 'seed-vote-c32-u1', 1, '2026-12-21T02:31:00.000Z', '2026-12-21T02:31:00.000Z');
INSERT INTO sj_comments (id, post_id, parent_id, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, is_hidden, is_seed, created_at, updated_at) VALUES (33, 16, NULL, '세무사 비용은 매출에 따라 다르지만 20~30만 원 정도 줬어요.', '소매점', '211.36', 'seed-ip-c33', 'seed-account-disabled', '', 0, 1, '2026-12-19T06:48:00.000Z', '2026-12-19T06:48:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 33, 'seed-vote-c33-u1', 1, '2026-12-19T06:48:00.000Z', '2026-12-19T06:48:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 33, 'seed-vote-c33-u2', 1, '2026-12-19T06:48:00.000Z', '2026-12-19T06:48:00.000Z');
INSERT INTO sj_comments (id, post_id, parent_id, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, is_hidden, is_seed, created_at, updated_at) VALUES (34, 16, NULL, '간편장부 사용 중인데 신고 기한 한 달 전에 서류 모으는 게 제일 힘들어요.', '미용실', '121.134', 'seed-ip-c34', 'seed-account-disabled', '', 0, 1, '2026-12-19T07:02:00.000Z', '2026-12-19T07:02:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 34, 'seed-vote-c34-u1', 1, '2026-12-19T07:02:00.000Z', '2026-12-19T07:02:00.000Z');
INSERT INTO sj_comments (id, post_id, parent_id, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, is_hidden, is_seed, created_at, updated_at) VALUES (35, 18, NULL, '어묵 3개 1,500원이면 동네 기준 적당해요.', '김밥집', '211.246', 'seed-ip-c35', 'seed-account-disabled', '', 0, 1, '2026-12-21T23:40:00.000Z', '2026-12-21T23:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 35, 'seed-vote-c35-u1', 1, '2026-12-21T23:40:00.000Z', '2026-12-21T23:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 35, 'seed-vote-c35-u2', 1, '2026-12-21T23:40:00.000Z', '2026-12-21T23:40:00.000Z');
INSERT INTO sj_comments (id, post_id, parent_id, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, is_hidden, is_seed, created_at, updated_at) VALUES (36, 13, NULL, '홈택스에서 신용카드 매출 자료 조회할 수 있어요. 경비 자료도 같이 나와요.', '식당', '175.223', 'seed-ip-c36', 'seed-account-disabled', '', 0, 1, '2026-12-22T02:40:00.000Z', '2026-12-22T02:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 36, 'seed-vote-c36-u1', 1, '2026-12-22T02:40:00.000Z', '2026-12-22T02:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 36, 'seed-vote-c36-u2', 1, '2026-12-22T02:40:00.000Z', '2026-12-22T02:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 36, 'seed-vote-c36-u3', 1, '2026-12-22T02:40:00.000Z', '2026-12-22T02:40:00.000Z');
INSERT INTO sj_comments (id, post_id, parent_id, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, is_hidden, is_seed, created_at, updated_at) VALUES (37, 11, NULL, '당근에 올리니까 동네 분들이 바로 지원해요.', '카페사장', '118.235', 'seed-ip-c37', 'seed-account-disabled', '', 0, 1, '2026-12-23T01:02:00.000Z', '2026-12-23T01:02:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 37, 'seed-vote-c37-u1', 1, '2026-12-23T01:02:00.000Z', '2026-12-23T01:02:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 37, 'seed-vote-c37-u2', 1, '2026-12-23T01:02:00.000Z', '2026-12-23T01:02:00.000Z');
INSERT INTO sj_comments (id, post_id, parent_id, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, is_hidden, is_seed, created_at, updated_at) VALUES (38, 7, NULL, '상인회 통해서 신청했는데 서류가 많아도 지원금이 꽤 됐어요.', '소매점', '211.36', 'seed-ip-c38', 'seed-account-disabled', '', 0, 1, '2026-12-19T03:10:00.000Z', '2026-12-19T03:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 38, 'seed-vote-c38-u1', 1, '2026-12-19T03:10:00.000Z', '2026-12-19T03:10:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 38, 'seed-vote-c38-u2', 1, '2026-12-19T03:10:00.000Z', '2026-12-19T03:10:00.000Z');
INSERT INTO sj_comments (id, post_id, parent_id, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, is_hidden, is_seed, created_at, updated_at) VALUES (39, 19, NULL, '현금영수증 의무 발행 기준은 업종마다 달라요. 일반 음식점은 10만 원이었나 그렇죠.', '식당', '175.223', 'seed-ip-c39', 'seed-account-disabled', '', 0, 1, '2026-12-23T02:40:00.000Z', '2026-12-23T02:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 39, 'seed-vote-c39-u1', 1, '2026-12-23T02:40:00.000Z', '2026-12-23T02:40:00.000Z');
INSERT INTO sj_comments (id, post_id, parent_id, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, is_hidden, is_seed, created_at, updated_at) VALUES (40, 1, NULL, '감사합니다! 익명으로 편하게 쓸 수 있어서 좋네요.', 'ㅇㅇ', '121.134', 'seed-ip-c40', 'seed-account-disabled', '', 0, 1, '2026-12-18T00:20:00.000Z', '2026-12-18T00:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 40, 'seed-vote-c40-u1', 1, '2026-12-18T00:20:00.000Z', '2026-12-18T00:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 40, 'seed-vote-c40-u2', 1, '2026-12-18T00:20:00.000Z', '2026-12-18T00:20:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 40, 'seed-vote-c40-u3', 1, '2026-12-18T00:20:00.000Z', '2026-12-18T00:20:00.000Z');
INSERT INTO sj_comments (id, post_id, parent_id, body, author_nick, ip_prefix, ip_hash, password_hash, password_salt, is_hidden, is_seed, created_at, updated_at) VALUES (41, 1, NULL, '글 고맙습니다. 많이 이용할게요.', '치킨집', '175.223', 'seed-ip-c41', 'seed-account-disabled', '', 0, 1, '2026-12-18T00:40:00.000Z', '2026-12-18T00:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 41, 'seed-vote-c41-u1', 1, '2026-12-18T00:40:00.000Z', '2026-12-18T00:40:00.000Z');
INSERT INTO sj_votes (target_type, target_id, voter_key, value, created_at, updated_at) VALUES ('comment', 41, 'seed-vote-c41-u2', 1, '2026-12-18T00:40:00.000Z', '2026-12-18T00:40:00.000Z');
