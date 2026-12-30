# Privacy and access notes

## Source fields

Customer Name and Customer ID identify people within this source and are omitted from the non-personal BI export. Postal Code is also omitted. Order ID remains in the working extract for distinct order counts and return joins. Do not publish line-level order identifiers.

## Illustrative protected fields

The assessment demonstration can use a clearly labelled dummy identity column. In Spark, demonstrate masking, salted SHA-256, and broad ranges on the dummy field. Keep the salt out of screenshots and files.

## HDFS permissions

Use a separate folder containing only a small synthetic file for the guest denial demonstration. Hadoop's HDFS user-name setting is a client-side identity setting. It does not authenticate a real user and does not replace operating-system and service security. Record the exact command and result from the student's own instructor-observed test.

## Ethics

Do not infer sensitive traits from names or locations. Return classification is exploratory, at order level, and has zero positive F1 at the default threshold in the completed Spark test. Do not use it to make customer decisions.
