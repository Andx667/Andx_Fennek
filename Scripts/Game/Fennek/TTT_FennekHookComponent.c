[ComponentEditorProps(category: "TTT/Fennek", description: "Winch hook: is carried and attached to something solid")]
class TTT_FennekHookComponentClass : TTT_FennekCarriedComponentClass
{
}

//! Hook on the winch cable. Attached to terrain or buildings it keeps its place, attached to a vehicle it moves along.
class TTT_FennekHookComponent : TTT_FennekCarriedComponent
{
	[Attribute(defvalue: "", uiwidget: UIWidgets.ResourceNamePicker, desc: "One metre of cable", params: "et")]
	protected ResourceName m_sCablePrefab;

	[RplProp()]
	protected bool m_bAttached;

	[RplProp()]
	protected RplId m_TargetId = RplId.Invalid();

	[RplProp()]
	protected vector m_vTargetOffset;

	protected IEntity m_Cable;

	static const float REACH = 2;

	//------------------------------------------------------------------------------------------------
	bool IsAttached()
	{
		return m_bAttached;
	}

	//------------------------------------------------------------------------------------------------
	//! Vehicle the hook is attached to, null for terrain and buildings
	IEntity GetTarget()
	{
		return FromId(m_TargetId);
	}

	//------------------------------------------------------------------------------------------------
	protected TTT_FennekWinchComponent GetWinch()
	{
		IEntity vehicle = FromId(m_VehicleId);
		if (!vehicle)
			return null;

		return TTT_FennekWinchComponent.Cast(vehicle.FindComponent(TTT_FennekWinchComponent));
	}

	//------------------------------------------------------------------------------------------------
	override bool IsConnected()
	{
		TTT_FennekWinchComponent winch = GetWinch();
		return winch && vector.Distance(winch.GetCableStart(), GetOwner().GetOrigin()) <= winch.GetCableLength();
	}

	//------------------------------------------------------------------------------------------------
	override void PickUp(IEntity user)
	{
		m_bAttached = false;
		m_TargetId = RplId.Invalid();
		super.PickUp(user);
	}

	//------------------------------------------------------------------------------------------------
	//! Server: attach to whatever the carrier stands in front of. Returns false if nothing is in reach.
	bool Attach()
	{
		IEntity carrier = GetCarrier();
		if (!carrier)
			return false;

		vector transform[4];
		carrier.GetWorldTransform(transform);
		array<IEntity> exclude = {GetOwner(), carrier};
		TraceParam trace = new TraceParam();
		trace.Start = transform[3] + "0 0.9 0";
		trace.End = trace.Start + transform[2] * REACH;
		trace.Flags = TraceFlags.WORLD | TraceFlags.ENTS;
		trace.ExcludeArray = exclude;
		float hit = GetOwner().GetWorld().TraceMove(trace, null);
		if (hit >= 1)
			return false;

		vector position = trace.Start + (trace.End - trace.Start) * hit;
		IEntity target = trace.TraceEnt;
		if (target)
			target = target.GetRootParent();

		if (target && ToId(target) == m_VehicleId)
			return false;

		m_TargetId = RplId.Invalid();
		if (Vehicle.Cast(target))
		{
			m_TargetId = ToId(target);
			m_vTargetOffset = target.CoordToLocal(position);
		}

		m_CarrierId = RplId.Invalid();
		m_vPosition = position;
		m_fYaw = carrier.GetYawPitchRoll()[0];
		m_bAttached = true;
		Replication.BumpMe();
		OnStateChanged();
		return true;
	}

	//------------------------------------------------------------------------------------------------
	override void EOnFrame(IEntity owner, float timeSlice)
	{
		super.EOnFrame(owner, timeSlice);

		IEntity target = GetTarget();
		if (m_bAttached && target)
			Move(target.CoordToParent(m_vTargetOffset), m_fYaw);

		if (RplSession.Mode() != RplMode.Dedicated)
			UpdateCable();
	}

	//------------------------------------------------------------------------------------------------
	//! One piece of cable, stretched from the winch to the hook. Only on this machine.
	protected void UpdateCable()
	{
		TTT_FennekWinchComponent winch = GetWinch();
		if (!winch || m_sCablePrefab.IsEmpty())
			return;

		if (!m_Cable)
			m_Cable = GetGame().SpawnEntityPrefab(Resource.Load(m_sCablePrefab), GetOwner().GetWorld());

		vector start = winch.GetCableStart();
		vector direction = GetOwner().GetOrigin() - start;
		float length = direction.Length();
		if (!m_Cable || length < 0.05)
			return;

		vector transform[4];
		Math3D.DirectionAndUpMatrix(direction.Normalized(), vector.Up, transform);
		transform[2] = transform[2] * length;
		transform[3] = start;
		m_Cable.SetWorldTransform(transform);
		m_Cable.Update();
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		if (m_Cable)
			SCR_EntityHelper.DeleteEntityAndChildren(m_Cable);

		super.OnDelete(owner);
	}
}

//! Action on the hook: attach it while carrying, take it otherwise.
class TTT_FennekHookAction : ScriptedUserAction
{
	protected TTT_FennekHookComponent m_Hook;

	//------------------------------------------------------------------------------------------------
	override void Init(IEntity pOwnerEntity, GenericComponent pManagerComponent)
	{
		m_Hook = TTT_FennekHookComponent.Cast(pOwnerEntity.FindComponent(TTT_FennekHookComponent));
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		return m_Hook && (!m_Hook.GetCarrier() || m_Hook.GetCarrier() == user);
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBePerformedScript(IEntity user)
	{
		return CanBeShownScript(user);
	}

	//------------------------------------------------------------------------------------------------
	//! With nothing in reach the hook is laid on the ground
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (!m_Hook || !Replication.IsServer())
			return;

		if (!m_Hook.GetCarrier())
			m_Hook.PickUp(pUserEntity);
		else if (m_Hook.GetCarrier() == pUserEntity && !m_Hook.Attach())
			m_Hook.PutDown();
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		if (m_Hook && m_Hook.GetCarrier())
			outName = "Attach hook";
		else
			outName = "Take hook";

		return true;
	}
}
