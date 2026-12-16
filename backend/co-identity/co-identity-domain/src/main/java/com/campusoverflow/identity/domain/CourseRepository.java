package com.campusoverflow.identity.domain;

import java.util.List;
import java.util.Optional;

public interface CourseRepository {
    Course save(Course course);

    Optional<Course> findById(long id);

    List<Course> findAll();

    boolean existsByCodeAndTerm(String code, String term);

    Optional<CourseMember> findMember(long courseId, long userId);

    CourseMember saveMember(CourseMember member);

    List<CourseMember> findMembers(long courseId);

    List<CourseMember> findPendingMembers(long courseId);

    /** 仅返回 APPROVED 的成员关系，用于「我的课程」。 */
    List<CourseMember> findMembershipsOfUser(long userId);

    /** 返回全部状态的成员关系（含 PENDING / REJECTED），用于课程列表展示申请状态。 */
    List<CourseMember> findAllMembershipsOfUser(long userId);
}
