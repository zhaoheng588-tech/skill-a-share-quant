#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""A股量化分析助手（AkShare 免费数据源）
用法:
  python a_share_quant.py daily 600519         # 日线行情+技术指标
  python a_share_quant.py indicators 600519    # MA/MACD/RSI/KDJ
  python a_share_quant.py hot-stocks           # 热门/涨幅榜
"""
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def get_daily(code):
    import akshare as ak
    df = ak.stock_zh_a_hist(symbol=code, period="daily", adjust="qfq")
    return df.tail(60)


def indicators(code):
    import akshare as ak
    df = ak.stock_zh_a_hist(symbol=code, period="daily", adjust="qfq")
    close = df["收盘"]
    # MA
    for n in (5, 10, 20):
        df[f"MA{n}"] = close.rolling(n).mean().round(2)
    # MACD
    ema12 = close.ewm(span=12).mean()
    ema26 = close.ewm(span=26).mean()
    dif = ema12 - ema26
    dea = dif.ewm(span=9).mean()
    df["MACD_DIF"] = dif.round(3)
    df["MACD_DEA"] = dea.round(3)
    df["MACD_HIST"] = (2 * (dif - dea)).round(3)
    # RSI
    delta = close.diff()
    up = delta.clip(lower=0).rolling(14).mean()
    down = (-delta.clip(upper=0)).rolling(14).mean()
    df["RSI14"] = (100 - 100 / (1 + up / down)).round(2)
    return df.tail(30)


def hot_stocks():
    import akshare as ak
    df = ak.stock_zh_a_spot_em()
    df = df.sort_values("涨跌幅", ascending=False).head(20)
    return df[["代码", "名称", "最新价", "涨跌幅", "成交额"]]


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    cmd = sys.argv[1]
    code = sys.argv[2] if len(sys.argv) > 2 else "600519"
    try:
        if cmd == "daily":
            df = get_daily(code)
            print(df[["日期", "开盘", "收盘", "最高", "最低", "成交量"]].to_string())
        elif cmd == "indicators":
            df = indicators(code)
            print(df[["日期", "收盘", "MA5", "MA10", "MA20", "MACD_DIF", "MACD_DEA", "RSI14"]].tail(15).to_string())
        elif cmd == "hot-stocks":
            print(hot_stocks().to_string())
        else:
            print(__doc__)
    except ImportError:
        print("请先安装: pip install akshare")
    except Exception as e:
        print(f"错误: {e}\n提示: 网络问题或代码无效，AkShare 数据来自公开源")


if __name__ == "__main__":
    main()
