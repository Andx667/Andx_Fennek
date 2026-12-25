[ComponentEditorProps(category: "TTT/Fennek", description: "Front winch: carry the hook to something solid and pull the vehicle there")]
class TTT_FennekWinchComponentClass : ScriptComponentClass
{
}

//! Vehicle side of the winch. The machine that simulates the vehicle applies the pull.
class TTT_FennekWinchComponent : ScriptComponent
{
	[Attribute(defvalue: "", uiwidget: UIWidgets.ResourceNamePicker, desc: "Hook", params: "et")]
	protected ResourceName m_sHookPrefab;

	[Attribute(defvalue: "0.19 0.8 2.82", uiwidget: UIWidgets.Coords, desc: "Where the cable leaves the winch")]
	protected vector m_vCableStart;

	[Attribute(defvalue: "30", desc: "Cable length in metres")]
	protected float m_fCableLength;

	[Attribute(defvalue: "80000", desc: "Highest pull in newtons (estimate)")]
	protected float m_fMaxForce;

	[Attribute(defvalue: "0.4", desc: "Winding speed in metres per second (estimate)")]
	protected float m_fSpeed;

	[RplProp()]
	protected RplId m_HookId = RplId.Invalid();

	[RplProp()]
	protected bool m_bPulling;

	static const float STOP_DISTANCE = 2.2;

	//------------------------------------------------------------------------------------------------
	TTT_FennekHookComponent GetHook()
	{
		IEntity hook = TTT_FennekCarriedComponent.FromId(m_HookId);
		if (!hook)
			return null;

		return TTT_FennekHookComponent.Cast(hook.FindComponent(TTT_FennekHookComponent));
	}

	//------------------------------------------------------------------------------------------------
	bool IsPulling()
	{
		return m_bPulling;
	}

	//------------------------------------------------------------------------------------------------
	float GetCableLength()
	{
		return m_fCableLength;
	}

	//------------------------------------------------------------------------------------------------
	vector GetCableStart()
	{
		return GetOwner().CoordToParent(m_vCableStart);
	}

	//------------------------------------------------------------------------------------------------
	//! Server: give the hook to a soldier
	void TakeHook(IEntity user)
	{
		if (GetHook() || m_sHookPrefab.IsEmpty() || TTT_FennekCarriedComponent.IsCarrying(user))
			return;

		Resource prefab = Resource.Load(m_sHookPrefab);
		RplComponent rpl = RplComponent.Cast(GetOwner().FindComponent(RplComponent));
		if (!prefab.IsValid() || !rpl)
			return;

		EntitySpawnParams params = new EntitySpawnParams();
		params.TransformMode = ETransformMode.WORLD;
		params.Transform[3] = GetCableStart();
		IEntity hook = GetGame().SpawnEntityPrefab(prefab, GetGame().GetWorld(), params);
		if (!hook)
			return;

		TTT_FennekHookComponent component = TTT_FennekHookComponent.Cast(hook.FindComponent(TTT_FennekHookComponent));
		component.Setup(rpl.Id(), GetCableStart(), 0);
		component.PickUp(user);
		m_HookId = TTT_FennekCarriedComponent.ToId(hook);
		Replication.BumpMe();
	}

	//------------------------------------------------------------------------------------------------
	//! Server
	void StowHook()
	{
		TTT_FennekHookComponent hook = GetHook();
		if (hook)
			RplComponent.DeleteRplEntity(hook.GetOwner(), false);

		m_HookId = RplId.Invalid();
		m_bPulling = false;
		Replication.BumpMe();
	}

	//------------------------------------------------------------------------------------------------
	//! Server
	void SetPulling(bool pulling)
	{
		TTT_FennekHookComponent hook = GetHook();
		m_bPulling = pulling && hook && hook.IsAttached();
		Replication.BumpMe();
	}

	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);

		if (GetGame().InPlayMode())
			SetEventMask(owner, EntityEvent.FIXEDFRAME);
	}

	//------------------------------------------------------------------------------------------------
	protected static bool IsSimulatedHere(IEntity entity)
	{
		RplComponent rpl = RplComponent.Cast(entity.FindComponent(RplComponent));
		return !rpl || rpl.IsOwner();
	}

	//------------------------------------------------------------------------------------------------
	override void EOnFixedFrame(IEntity owner, float timeSlice)
	{
		if (!m_bPulling)
			return;

		TTT_FennekHookComponent hook = GetHook();
		if (!hook || !hook.IsAttached())
		{
			if (Replication.IsServer())
				SetPulling(false);

			return;
		}

		vector start = GetCableStart();
		vector end = hook.GetOwner().GetOrigin();
		vector direction = end - start;
		float distance = direction.Length();
		if (distance < STOP_DISTANCE)
		{
			if (Replication.IsServer())
				SetPulling(false);

			return;
		}

		direction = direction.Normalized();
		IEntity target = hook.GetTarget();
		vector speed = SpeedAt(owner, start);
		if (target)
			speed = speed - SpeedAt(target, end);

		// full pull while standing, less and less as the winding speed is reached
		float force = m_fMaxForce * Math.Clamp((m_fSpeed - vector.Dot(speed, direction)) / m_fSpeed, 0, 1);
		Pull(owner, start, direction * force * timeSlice);
		if (target)
			Pull(target, end, direction * -force * timeSlice);
	}

	//------------------------------------------------------------------------------------------------
	protected static vector SpeedAt(IEntity entity, vector position)
	{
		Physics physics = entity.GetPhysics();
		if (!physics || !physics.IsDynamic())
			return vector.Zero;

		return physics.GetVelocityAt(position);
	}

	//------------------------------------------------------------------------------------------------
	protected static void Pull(IEntity entity, vector position, vector impulse)
	{
		Physics physics = entity.GetPhysics();
		if (!physics || !physics.IsDynamic() || !IsSimulatedHere(entity))
			return;

		physics.SetActive(ActiveState.ACTIVE);
		physics.ApplyImpulseAt(position, impulse);
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		if (Replication.IsServer())
		{
			TTT_FennekHookComponent hook = GetHook();
			if (hook)
				RplComponent.DeleteRplEntity(hook.GetOwner(), false);
		}

		super.OnDelete(owner);
	}
}

//! Action at the front: take the hook or stow it.
class TTT_FennekWinchHookAction : ScriptedUserAction
{
	protected TTT_FennekWinchComponent m_Winch;

	//------------------------------------------------------------------------------------------------
	override void Init(IEntity pOwnerEntity, GenericComponent pManagerComponent)
	{
		m_Winch = TTT_FennekWinchComponent.Cast(pOwnerEntity.FindComponent(TTT_FennekWinchComponent));
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBePerformedScript(IEntity user)
	{
		if (!m_Winch || m_Winch.IsPulling())
			return false;

		if (!m_Winch.GetHook() && TTT_FennekCarriedComponent.IsCarrying(user))
		{
			SetCannotPerformReason(TTT_FennekCarriedComponent.HANDS_FULL);
			return false;
		}

		return true;
	}

	//------------------------------------------------------------------------------------------------
	//! Not through the windscreen
	override bool CanBeShownScript(IEntity user)
	{
		ChimeraCharacter character = ChimeraCharacter.Cast(user);
		return m_Winch && character && !character.IsInVehicle();
	}

	//------------------------------------------------------------------------------------------------
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (!m_Winch || !Replication.IsServer())
			return;

		if (m_Winch.GetHook())
			m_Winch.StowHook();
		else
			m_Winch.TakeHook(pUserEntity);
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		if (m_Winch && m_Winch.GetHook())
			outName = "Stow winch hook";
		else
			outName = "Take winch hook";

		return true;
	}
}

//! Action at the winch panel: start or stop winding.
class TTT_FennekWinchPullAction : ScriptedUserAction
{
	protected TTT_FennekWinchComponent m_Winch;

	//------------------------------------------------------------------------------------------------
	override void Init(IEntity pOwnerEntity, GenericComponent pManagerComponent)
	{
		m_Winch = TTT_FennekWinchComponent.Cast(pOwnerEntity.FindComponent(TTT_FennekWinchComponent));
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		return m_Winch && m_Winch.GetHook() && m_Winch.GetHook().IsAttached();
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBePerformedScript(IEntity user)
	{
		return CanBeShownScript(user);
	}

	//------------------------------------------------------------------------------------------------
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (m_Winch && Replication.IsServer())
			m_Winch.SetPulling(!m_Winch.IsPulling());
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		if (m_Winch && m_Winch.IsPulling())
			outName = "Stop winch";
		else
			outName = "Winch in";

		return true;
	}
}
