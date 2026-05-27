#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""命令行工具：记录每天的代码提交目标和完成情况。"""

import argparse
import datetime as dt
import json
import os
import sys

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "commit_data.json")


def load_data():
    if not os.path.exists(DATA_FILE):
        return {}
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return {}


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def date_key(d):
    return d.strftime("%Y-%m-%d")


def today_key():
    return date_key(dt.date.today())


def get_day(data, d_key):
    if d_key not in data:
        data[d_key] = {"goal": 0, "done": 0}
    return data[d_key]


def cmd_goal(goal):
    if not isinstance(goal, int) or goal <= 0:
        print("错误：目标次数必须是正整数（1, 2, 3...）", file=sys.stderr)
        sys.exit(1)
    data = load_data()
    day = get_day(data, today_key())
    day["goal"] = goal
    save_data(data)
    print(f"已将今日目标设置为 {goal} 次提交")


def cmd_done():
    data = load_data()
    day = get_day(data, today_key())
    day["done"] += 1
    save_data(data)
    print(f"已记录完成 1 次提交，今日累计：{day['done']} 次")


def print_day_status(d_key, day, width=20):
    goal = day.get("goal", 0)
    done = day.get("done", 0)
    if goal > 0:
        rate = done / goal * 100
        print(f"{d_key:{width}} 完成 {done}/{goal} ({rate:.1f}%)")
    else:
        print(f"{d_key:{width}} 完成 {done} 次（未设目标）")


def cmd_status():
    data = load_data()
    d_key = today_key()
    day = data.get(d_key, {"goal": 0, "done": 0})
    goal = day.get("goal", 0)
    done = day.get("done", 0)
    if goal > 0:
        rate = done / goal * 100
        print(f"今日 ({d_key})：完成 {done} 次 / 目标 {goal} 次，完成率 {rate:.1f}%")
        if done >= goal:
            print("🎉 已达成今日目标！")
        else:
            print(f"还差 {goal - done} 次达成目标")
    else:
        print(f"今日 ({d_key})：完成 {done} 次，尚未设置目标")


def cmd_week():
    data = load_data()
    today = dt.date.today()
    start = today - dt.timedelta(days=today.weekday())
    print("本周完成情况：")
    total_done = 0
    total_goal = 0
    for i in range(7):
        d = start + dt.timedelta(days=i)
        d_key = date_key(d)
        weekday_cn = ["一", "二", "三", "四", "五", "六", "日"][d.weekday()]
        label = f"{d_key} (周{weekday_cn})"
        if d_key in data:
            day = data[d_key]
            done = day.get("done", 0)
            goal = day.get("goal", 0)
            total_done += done
            total_goal += goal
            if goal > 0:
                rate = done / goal * 100
                print(f"  {label}: 完成 {done}/{goal} ({rate:.1f}%)")
            else:
                print(f"  {label}: 完成 {done} 次（未设目标）")
        else:
            print(f"  {label}: 未设置")
    if total_goal > 0:
        print(f"本周合计：完成 {total_done}/{total_goal} ({total_done / total_goal * 100:.1f}%)")
    else:
        print(f"本周合计：完成 {total_done} 次（未设目标）")


def main():
    parser = argparse.ArgumentParser(
        description="记录每天的代码提交目标和完成情况"
    )
    sub = parser.add_subparsers(dest="command")

    p_goal = sub.add_parser("goal", help="设置今日提交目标次数")
    p_goal.add_argument("goal", type=int, help="今天要完成的提交次数")

    sub.add_parser("done", help="记录完成一次提交")
    sub.add_parser("status", help="查看今日完成情况")
    sub.add_parser("week", help="查看本周完成情况")

    args = parser.parse_args()
    if args.command == "goal":
        cmd_goal(args.goal)
    elif args.command == "done":
        cmd_done()
    elif args.command == "status":
        cmd_status()
    elif args.command == "week":
        cmd_week()
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
