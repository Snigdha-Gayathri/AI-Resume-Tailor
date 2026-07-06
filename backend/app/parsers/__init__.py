"""Document and JD parsers."""
from app.parsers.jd_parser import JDData, parse_jd
from app.parsers.txt_parser import read_txt

__all__ = ["JDData", "parse_jd", "read_txt"]
