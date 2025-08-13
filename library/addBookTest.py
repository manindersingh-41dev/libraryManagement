import time
# import models


# with open('tesitingFiles/authors_dataset.csv','r') as authors:
#     for author in authors.readlines():
#         n = author.split(',',maxsplit=1)[0]
#         a = author.split(',',maxsplit=1)[1]
#         print(f"{n}\t{a}")

with open('tesitingFiles/books_dataset.csv','r') as books:
    for book in books.readlines():
        b_n = book.split(',', maxsplit=5)[0]
        gen = book.split(',', maxsplit=5)[1]
        print(f"{b_n}\t{gen}\n")
