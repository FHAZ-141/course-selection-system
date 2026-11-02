'use strict';

/**
 * 真实性能测量脚本 —— 为《3-测试报告》性能图表提供实测数据。
 *
 * 与 test/stress-test.js 的分工：
 *   · stress-test.js 测"正确性"（10 抢 3 是否超卖），断言式；
 *   · 本脚本测"响应时间"，逐请求记录耗时，输出分位数。
 *
 * 用法：node report-tools/bench.js [--base http://127.0.0.1:3000] [--rounds 30]
 * 输出：report-tools/data/real_metrics.json
 */

const fs = require('node:fs');
const path = require('node:path');

const args = process.argv.slice(2);
const argOf = (name, dft) => {
  const i = args.indexOf(`--${name}`);
  return i >= 0 ? args[i + 1] : dft;
};

const BASE = argOf('base', 'http://127.0.0.1:3000');
const ROUNDS = Number(argOf('rounds', 30));
const OUT = path.resolve(__dirname, 'data', 'real_metrics.json');

/** 带 cookie 的极简 HTTP 客户端 */
function makeClient() {
  let cookie = '';
  async function req(method, url, form) {
    const t0 = process.hrtime.bigint();
    const headers = { Accept: 'text/html' };
    if (cookie) headers.Cookie = cookie;
    let body;
    if (form) {
      headers['Content-Type'] = 'application/x-www-form-urlencoded';
      body = new URLSearchParams(form).toString();
    }
    const res = await fetch(BASE + url, {
      method, headers, body, redirect: 'manual'
    });
    const text = await res.text();
    const ms = Number(process.hrtime.bigint() - t0) / 1e6;
    const setCookie = res.headers.getSetCookie?.() || [];
    if (setCookie.length) cookie = setCookie.map((c) => c.split(';')[0]).join('; ');
    return { status: res.status, ms, len: text.length };
  }
  return {
    get: (u) => req('GET', u),
    post: (u, f) => req('POST', u, f)
  };
}

function stats(samples) {
  const v = [...samples].sort((a, b) => a - b);
  const q = (p) => v[Math.min(v.length - 1, Math.floor(p * v.length))];
  const sum = v.reduce((a, b) => a + b, 0);
  return {
    n: v.length,
    min: +v[0].toFixed(2),
    p50: +q(0.5).toFixed(2),
    p90: +q(0.9).toFixed(2),
    p99: +q(0.99).toFixed(2),
    max: +v[v.length - 1].toFixed(2),
    mean: +(sum / v.length).toFixed(2)
  };
}

async function bench(client, label, url, rounds) {
  const samples = [];
  for (let i = 0; i < rounds; i += 1) {
    // eslint-disable-next-line no-await-in-loop
    const r = await client.get(url);
    samples.push(r.ms);
  }
  return [label, stats(samples)];
}

async function main() {
  const report = {
    measured_at: new Date().toISOString(),
    node: process.version,
    platform: `${process.platform} ${process.arch}`,
    base: BASE,
    rounds: ROUNDS,
    endpoints: {},
    dataset: {},
    suites: {},
    notes: []
  };

  const anon = makeClient();
  const student = makeClient();
  const teacher = makeClient();
  const admin = makeClient();

  // ---- 登录（用演示数据里的账号；密码见 src/db/seed.js） ----
  const login = async (client, account, password) => {
    const r = await client.post('/login', { username: account, password });
    if (r.status !== 302) throw new Error(`登录失败 ${account}: ${r.status}`);
  };
  await login(student, '2024010101', '123456');
  await login(teacher, 'T1001', '123456');
  await login(admin, 'admin', '123456');

  // ---- 逐接口计时 ----
  const plan = [
    [anon, 'GET /login（登录页）', '/login'],
    [anon, 'GET /health（健康检查）', '/health'],
    [student, 'GET /（学生首页）', '/'],
    [student, 'GET /courses（课程列表 33 门）', '/courses'],
    [student, 'GET /courses/:id（课程详情）', '/courses/1'],
    [student, 'GET /enrollments/my（我的选课）', '/enrollments/my'],
    [student, 'GET /announcements（公告列表）', '/announcements'],
    [teacher, 'GET /teacher（教师首页）', '/teacher'],
    [teacher, 'GET /teacher/courses（我的课程）', '/teacher/courses'],
    [teacher, 'GET /teacher/conflicts（授课冲突）', '/teacher/conflicts'],
    [admin, 'GET /admin/enrollments（选课统计）', '/admin/enrollments']
  ];

  for (const [client, label, url] of plan) {
    // eslint-disable-next-line no-await-in-loop
    const [k, s] = await bench(client, label, url, ROUNDS);
    report.endpoints[k] = s;
    console.log(`  ${k.padEnd(34)} p50 ${String(s.p50).padStart(7)} ms  p99 ${String(s.p99).padStart(7)} ms`);
  }

  // ---- 数据集规模（直接查库，保证与正文口径一致） ----
  const db = require('../src/db');
  const one = async (sql) => Number((await db.get(sql))?.c ?? 0);
  report.dataset = {
    users: await one('SELECT COUNT(*) AS c FROM user'),
    students: await one("SELECT COUNT(*) AS c FROM user WHERE role='student'"),
    teachers: await one("SELECT COUNT(*) AS c FROM user WHERE role='teacher'"),
    admins: await one("SELECT COUNT(*) AS c FROM user WHERE role='admin'"),
    courses: await one('SELECT COUNT(*) AS c FROM course'),
    class_times: await one('SELECT COUNT(*) AS c FROM class_time'),
    enrollments: await one('SELECT COUNT(*) AS c FROM enrollment'),
    announcements: await one('SELECT COUNT(*) AS c FROM announcement')
  };
  console.log('  数据集：', JSON.stringify(report.dataset));

  fs.mkdirSync(path.dirname(OUT), { recursive: true });
  fs.writeFileSync(OUT, `${JSON.stringify(report, null, 2)}\n`, 'utf-8');
  console.log(`\n写入 ${OUT}`);
  await db.close?.();
}

main().catch((e) => {
  console.error('bench 失败：', e.message);
  process.exitCode = 1;
});
