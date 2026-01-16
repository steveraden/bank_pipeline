This program is the final project for a Coursera/IDB course
https://www.coursera.org/learn/python-project-for-data-engineering

The project was to a create pipeline of processing on web-sourced statistics on the world's largest banks using typical Python tool-set of pandas, numpy, and BeautifulSoup

# A Wikipedia archived list of the world's largest banks is requested
# The file is parsed with BeuatifulSoup and piped into a Pandas dataframe
# Exchange rate data is used to enriched to get market cap total in additional currences
# The data is saved to a file with a call to DataFrame.to_csv()
# The data is saved to a sqlite3 database by calling DataFrame.to_sql()
# The sql database is queried
