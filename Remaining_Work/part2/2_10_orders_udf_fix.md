# Part 2.10 UDF fix

The lab manual's math cell calls orders_udf. That variable must exist before the cell runs. When the math cell runs on its own, Python raises NameError: name 'orders_udf' is not defined.

The preceding UDF cell defines orders_udf from df and adds the Price Category column. Run that cell before the math cell, or define the DataFrame again in the same session. For this project, the Sales column replaces the manual's sample Amount column.

    orders_udf = df.withColumn("Price Category", amount_udf(F.col("Sales")))
    df_math = (
        orders_udf
        .withColumn("DiscountedPrice", F.round(F.col("Sales") * 0.9, 2))
        .withColumn("BonusPoints", F.ceil(F.col("Sales") / 100))
    )

The discounted amount and bonus points are derived examples, not recorded source columns.
