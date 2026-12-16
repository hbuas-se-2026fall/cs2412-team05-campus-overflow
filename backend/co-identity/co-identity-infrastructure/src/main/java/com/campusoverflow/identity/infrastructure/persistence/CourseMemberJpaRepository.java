package com.campusoverflow.identity.infrastructure.persistence;

import java.util.List;
import java.util.Optional;
import org.springframework.data.jpa.repository.JpaRepository;

public interface CourseMemberJpaRepository extends JpaRepository<CourseMemberJpaEntity, Long> {
    Optional<CourseMemberJpaEntity> findByCourseIdAndUserId(long courseId, long userId);

    List<CourseMemberJpaEntity> findByCourseIdAndStatus(long courseId, String status);

    /** 待审申请按提交时间升序，与 CourseMemberView.joinedAt 的契约说明一致。 */
    List<CourseMemberJpaEntity> findByCourseIdAndStatusOrderByJoinedAtAsc(long courseId, String status);

    List<CourseMemberJpaEntity> findByUserIdAndStatus(long userId, String status);

    List<CourseMemberJpaEntity> findByUserIdOrderByJoinedAtAsc(long userId);
}
