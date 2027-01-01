CREATE TABLE EntryLinks(id INTEGER,
                        site TEXT,
                        link TEXT,
                        PRIMARY KEY (id, site));

-- id may not be unique on its own; site also matters.
-- site may only be picrew or meiker
CREATE TABLE Entries(id INTEGER REFERENCES EntryLinks,
                     site TEXT REFERENCES EntryLinks,
                     name TEXT,
                     PRIMARY KEY (id, site),
                     FOREIGN KEY (id, site) REFERENCES EntryLinks);

-- non-picrews/meikers don't have ids, so they need a separate table
-- they will also only have the link and the category they're a part of.
CREATE TABLE OtherSiteEntries(name TEXT PRIMARY KEY,
                              link TEXT,
                              category TEXT);
                     
CREATE TABLE FemEntries(id INTEGER REFERENCES EntryLinks,
                        site REFERENCES EntryLinks,
                        FOREIGN KEY (id, site) REFERENCES EntryLinks);

CREATE TABLE MascEntries(id INTEGER REFERENCES EntryLinks,
                         site REFERENCES EntryLinks,
                         FOREIGN KEY (id, site) REFERENCES EntryLinks);

CREATE TABLE AnyEntries(id INTEGER REFERENCES EntryLinks,
                        site REFERENCES EntryLinks,
                        FOREIGN KEY (id, site) REFERENCES EntryLinks);

CREATE TABLE CoupleEntries(id INTEGER REFERENCES EntryLinks,
                           site REFERENCES EntryLinks,
                           straight INTEGER,
                           lesbian INTEGER,
                           gay INTEGER,
                           FOREIGN KEY (id, site) REFERENCES EntryLinks);

CREATE TABLE OtherEntries(id INTEGER REFERENCES EntryLinks,
                          site REFERENCES EntryLinks,
                          FOREIGN KEY (id, site) REFERENCES EntryLinks);
