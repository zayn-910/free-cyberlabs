Open one hint at a time. Try for 10 more minutes before opening the next.

The search reads from the database using a query built from your text. Before the query
runs, the app strips SQL comment markers (the -- line comment, the # marker, and /* */
blocks) and the word OR. So your usual trick of ending the line with a comment to ignore
the rest of the query will not work here. Try building a UNION that returns the same
number of columns as the book list.
