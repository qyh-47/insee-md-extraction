"""
Main entry point for INSEE metadata extraction pipeline.

Usage:
    python main.py --source insee
    python main.py --source insee --skills extract normalize
    python main.py --source insee --force
"""

import argparse
import logging
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.agent import MetadataExtractionAgent


def setup_logging(level: str = "INFO"):
    """Configure logging."""
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Metadata Extraction Pipeline (Skill-based Agent)'
    )
    
    parser.add_argument(
        '--source',
        default='insee',
        help='Source to extract (default: insee)'
    )
    
    parser.add_argument(
        '--skills',
        nargs='+',
        default=None,
        help='Skills to execute (default: all in order)'
    )
    
    parser.add_argument(
        '--output-dir',
        default='data/output',
        help='Output directory (default: data/output)'
    )
    
    parser.add_argument(
        '--config-dir',
        default='src/config',
        help='Configuration directory (default: src/config)'
    )
    
    parser.add_argument(
        '--data-dir',
        default='data',
        help='Data directory (default: data)'
    )
    
    parser.add_argument(
        '--force',
        action='store_true',
        help='Force re-execution even if outputs exist'
    )
    
    parser.add_argument(
        '--list-skills',
        action='store_true',
        help='List all available skills and exit'
    )
    
    parser.add_argument(
        '--log-level',
        default='INFO',
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        help='Logging level (default: INFO)'
    )
    
    args = parser.parse_args()
    
    # Setup logging
    setup_logging(args.log_level)
    logger = logging.getLogger(__name__)
    
    # Initialize agent
    agent = MetadataExtractionAgent(
        config_dir=args.config_dir,
        output_dir=args.output_dir,
        data_dir=args.data_dir
    )
    
    # List skills if requested
    if args.list_skills:
        print("\nAvailable Skills:")
        print("=" * 50)
        for skill_name in agent.list_skills():
            info = agent.get_skill_info(skill_name)
            print(f"\n{skill_name}:")
            print(f"  Description: {info['description']}")
            print(f"  Inputs: {info['inputs']}")
            print(f"  Outputs: {info['outputs']}")
        print("=" * 50)
        return 0
    
    logger.info(f"Starting extraction pipeline for: {args.source}")
    logger.info(f"Output directory: {args.output_dir}")
    
    if args.skills:
        logger.info(f"Skills to execute: {args.skills}")
    
    # Run pipeline
    try:
        result = agent.run(
            source=args.source,
            skills=args.skills,
            force=args.force
        )
        
        logger.info(f"Pipeline completed with status: {result['status']}")
        
        if result['status'] == 'success':
            # Print summary
            print("\n" + "=" * 50)
            print("EXTRACTION COMPLETE")
            print("=" * 50)
            print(f"Source: {result['source']}")
            print(f"Skills executed: {len(result['skill_results'])}")
            for skill_name, skill_result in result['skill_results'].items():
                print(f"  - {skill_name}")
            print("=" * 50)
            return 0
        else:
            print(f"\nPipeline failed: {result.get('errors', [])}")
            return 1
    
    except Exception as e:
        logger.error(f"Pipeline error: {e}")
        return 1


if __name__ == '__main__':
    sys.exit(main())