import argparse, os, json
from .collector import collect_tweets
# from .alternative_collector import collect_alternative_data
from .alternative import collect_alternative_data
from .processor import process
from .analyzer import analyze
from .config import RAW_OUT, CLEAN_PARQUET, PLOTS_DIR
from .utils import log

def main():
    parser = argparse.ArgumentParser(description="Enhanced Market Intelligence Pipeline")
    sub = parser.add_subparsers(dest="cmd", required=True)

    # Collection command with fallback options
    p_collect = sub.add_parser("collect", help="Collect market data (Twitter + fallbacks)")
    p_collect.add_argument("--limit", type=int, default=2200, help="Number of data points to collect")
    p_collect.add_argument("--out", type=str, default=RAW_OUT, help="Output JSONL file")
    p_collect.add_argument("--append", action="store_true", help="Append to existing file")
    p_collect.add_argument("--twitter-only", action="store_true", help="Only try Twitter scraping")
    p_collect.add_argument("--alternative-only", action="store_true", help="Skip Twitter, use alternatives")
    p_collect.add_argument("--news-api-key", type=str, help="News API key for news collection")
    p_collect.add_argument("--min-success-rate", type=float, default=0.3, 
                          help="Minimum success rate before switching to alternatives (0.3 = 30%)")

    p_process = sub.add_parser("process", help="Clean & normalize → Parquet")
    p_process.add_argument("--input", type=str, default=RAW_OUT, help="Input JSONL")
    p_process.add_argument("--output", type=str, default=CLEAN_PARQUET, help="Output Parquet")

    p_analyze = sub.add_parser("analyze", help="Compute signals & plots")
    p_analyze.add_argument("--input", type=str, default=CLEAN_PARQUET, help="Input Parquet")
    p_analyze.add_argument("--report", type=str, default="data/report.json", help="Report JSON path")
    p_analyze.add_argument("--plot-dir", type=str, default=PLOTS_DIR, help="Directory for plots")

    # New emergency command for when everything fails
    p_emergency = sub.add_parser("emergency", help="Generate synthetic data for testing/demo")
    p_emergency.add_argument("--limit", type=int, default=1000, help="Number of synthetic records")
    p_emergency.add_argument("--out", type=str, default=RAW_OUT, help="Output file")

    args = parser.parse_args()

    if args.cmd == "collect":
        total_collected = 0
        
        # Strategy 1: Try Twitter scraping first (unless skipped)
        if not args.alternative_only:
            log.info("Attempting Twitter data collection...")
            try:
                twitter_collected = collect_tweets(
                    limit=args.limit, 
                    out_path=args.out, 
                    append=args.append
                )
                total_collected += twitter_collected
                
                success_rate = twitter_collected / args.limit if args.limit > 0 else 0
                log.info(f"Twitter collection success rate: {success_rate:.2%}")
                
                # If Twitter scraping was successful enough, we're done
                if success_rate >= args.min_success_rate and not args.twitter_only:
                    log.info("Twitter collection successful, skipping alternatives")
                    return
                    
            except Exception as e:
                log.error(f"Twitter collection failed completely: {str(e)}")
                twitter_collected = 0
        
        # Strategy 2: Use alternative data sources
        if not args.twitter_only and total_collected < args.limit * args.min_success_rate:
            log.info("Twitter collection insufficient, switching to alternative sources...")
            
            remaining_needed = max(0, args.limit - total_collected)
            if remaining_needed > 0:
                try:
                    alt_collected = collect_alternative_data(
                        limit=remaining_needed,
                        out_path=args.out if total_collected == 0 else f"{args.out}.alt",
                        news_api_key=args.news_api_key
                    )
                    
                    # If we have both Twitter and alternative data, merge them
                    if total_collected > 0 and alt_collected > 0:
                        _merge_data_files(args.out, f"{args.out}.alt", args.out)
                        os.remove(f"{args.out}.alt")
                    
                    total_collected += alt_collected
                    
                except Exception as e:
                    log.error(f"Alternative collection also failed: {str(e)}")
        
        # Final status
        final_success_rate = total_collected / args.limit if args.limit > 0 else 0
        log.info(f"Total collected: {total_collected}/{args.limit} ({final_success_rate:.1%})")
        
        if total_collected < args.limit * 0.1:  # Less than 10% success
            log.error("Severe data collection failure. Consider:")
            log.error("1. Checking internet connection")
            log.error("2. Using --alternative-only flag")
            log.error("3. Running 'emergency' command for synthetic data")
            log.error("4. Implementing additional data sources")
        
    elif args.cmd == "process":
        n = process(input_path=args.input, output_path=args.output)
        log.info(f"Processed rows: {n}")
        
    elif args.cmd == "analyze":
        rep = analyze(input_path=args.input, report_path=args.report, plot_dir=args.plot_dir)
        print(json.dumps(rep, indent=2, ensure_ascii=False))
        
    elif args.cmd == "emergency":
        log.info("Generating synthetic data for emergency use...")
        from .alternative_collector import AlternativeDataCollector
        
        collector = AlternativeDataCollector()
        synthetic_data = collector.generate_synthetic_market_data(args.limit)
        
        with open(args.out, 'w', encoding='utf-8') as f:
            for item in synthetic_data:
                f.write(json.dumps(item) + '\n')
        
        log.info(f"Generated {len(synthetic_data)} synthetic records → {args.out}")
        print(f"Emergency data generated: {len(synthetic_data)} records")


def _merge_data_files(file1: str, file2: str, output: str):
    """Merge two JSONL files."""
    all_lines = []
    
    # Read both files
    for filepath in [file1, file2]:
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8') as f:
                all_lines.extend(f.readlines())
    
    # Write merged data
    with open(output, 'w', encoding='utf-8') as f:
        f.writelines(all_lines)
    
    log.info(f"Merged {len(all_lines)} records from {file1} and {file2} → {output}")


if __name__ == "__main__":
    main()