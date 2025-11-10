(define (problem p1)
  (:domain campus-logistics)
  (:objects
    p1 - package
    t1 - truck
    l1 l2 - location
    c1 - city
  )
  (:init
    (in-city l1 c1)
    (in-city l2 c1)
    (at p1 l1)
    (at t1 l1)
  )
  (:goal
    (and (at p1 l2))
  )
)
